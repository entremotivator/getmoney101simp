import streamlit as st
from supabase import create_client, Client
from typing import Optional, Dict, Any
import requests
import json
from datetime import datetime, timedelta

# ------------------------
# Supabase Client
# ------------------------
try:
    SUPABASE_URL = st.secrets["supabase"]["url"]
    SUPABASE_ANON_KEY = st.secrets["supabase"]["anon_key"]
except Exception:
    # Fallback for testing or when secrets are not configured
    SUPABASE_URL = "https://your-project.supabase.co"
    SUPABASE_ANON_KEY = "your-anon-key"

def init_supabase() -> Client:
    """Initialize and return Supabase client."""
    try:
        return create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
    except Exception as e:
        st.warning(f"Supabase initialization failed: {e}")
        return None

supabase: Client = init_supabase()

# ------------------------
# Authentication State
# ------------------------
def initialize_auth_state():
    """Initialize authentication-related session state variables."""
    if "user" not in st.session_state:
        st.session_state.user = None
    if "access_token" not in st.session_state:
        st.session_state.access_token = None

def get_user_client() -> Optional[Client]:
    """Return Supabase client authorized with current user's access token."""
    if "access_token" not in st.session_state or st.session_state.access_token is None:
        return None
    client = init_supabase()
    client.auth.session = {"access_token": st.session_state.access_token}
    return client

# ------------------------
# Authentication Functions
# ------------------------
def login(email: str, password: str):
    """Handle user login."""
    try:
        if not supabase:
            st.error("Supabase client not initialized. Please check configuration.")
            return None
            
        auth = supabase.auth.sign_in_with_password({"email": email, "password": password})
        if auth and auth.session:
            st.session_state.access_token = auth.session.access_token
            st.session_state.user = auth.user
        return auth
    except Exception as e:
        st.error(f"Login failed: {e}")
        return None

def signup(email: str, password: str):
    """Handle user signup."""
    try:
        if not supabase:
            st.error("Supabase client not initialized. Please check configuration.")
            return None
            
        auth = supabase.auth.sign_up({"email": email, "password": password})
        if auth and auth.session:
            st.session_state.access_token = auth.session.access_token
            st.session_state.user = auth.user

            # Initialize usage tracking (optional)
            try:
                from utils.database import initialize_user_usage
                initialize_user_usage(str(auth.user.id), email)
            except ImportError:
                pass  # skip if database module not available

        return auth
    except Exception as e:
        st.error(f"Signup failed: {e}")
        return None

def logout():
    """Handle user logout."""
    st.session_state.user = None
    st.session_state.access_token = None
    st.success("Logged out successfully!")
    st.rerun()

# ------------------------
# Auth UI Page
# ------------------------
def show_auth_page():
    """Display authentication page with login/signup tabs."""
    st.subheader("🔐 Please sign in to continue")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])

    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login")
            
            if login_button and email and password:
                user = login(email, password)
                if user:
                    st.success("Logged in successfully!")
                    st.rerun()

    with tab2:
        with st.form("signup_form"):
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm Password", type="password")
            signup_button = st.form_submit_button("Sign Up")
            
            if signup_button and email and password:
                if password != confirm_password:
                    st.error("Passwords do not match!")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters long!")
                else:
                    user = signup(email, password)
                    if user:
                        st.success("Account created and logged in!")
                        st.rerun()

# ------------------------
# WordPress JWT Authentication
# ------------------------
def wp_login(username: str, password: str) -> Optional[Dict[str, Any]]:
    """
    Authenticate user with WordPress JWT.
    
    Args:
        username: WordPress username or email
        password: WordPress password
        
    Returns:
        Dict containing user data and token if successful, None otherwise
    """
    try:
        # Get WordPress configuration
        from utils.config import get_config
        config = get_config()
        
        if not config:
            st.error("WordPress configuration not found")
            return None
            
        wp_url = config.get("wp_url")
        if not wp_url:
            st.error("WordPress URL not configured")
            return None
            
        # Prepare login endpoint
        login_url = f"{wp_url.rstrip('/')}/wp-json/jwt-auth/v1/token"
        
        # Login payload
        login_data = {
            "username": username,
            "password": password
        }
        
        # Make login request
        response = requests.post(
            login_url,
            json=login_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            token_data = response.json()
            
            # Validate token response
            if "token" in token_data and "user_email" in token_data:
                # Store token in session state for future requests
                st.session_state.wp_token = token_data["token"]
                st.session_state.wp_token_expires = datetime.now() + timedelta(hours=24)
                
                return {
                    "user_id": token_data.get("user_id"),
                    "user_email": token_data.get("user_email"),
                    "user_nicename": token_data.get("user_nicename"),
                    "user_display_name": token_data.get("user_display_name"),
                    "token": token_data["token"]
                }
            else:
                st.error("Invalid token response from WordPress")
                return None
                
        elif response.status_code == 403:
            st.error("Invalid username or password")
            return None
        else:
            st.error(f"WordPress login failed: {response.status_code}")
            return None
            
    except requests.exceptions.Timeout:
        st.error("WordPress login request timed out")
        return None
    except requests.exceptions.ConnectionError:
        st.error("Could not connect to WordPress server")
        return None
    except Exception as e:
        st.error(f"WordPress login error: {str(e)}")
        return None

def wp_validate_token(token: str) -> bool:
    """
    Validate WordPress JWT token.
    
    Args:
        token: JWT token to validate
        
    Returns:
        True if token is valid, False otherwise
    """
    try:
        from utils.config import get_config
        config = get_config()
        
        if not config:
            return False
            
        wp_url = config.get("wp_url")
        if not wp_url:
            return False
            
        # Prepare validation endpoint
        validate_url = f"{wp_url.rstrip('/')}/wp-json/jwt-auth/v1/token/validate"
        
        # Make validation request
        response = requests.post(
            validate_url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            timeout=10
        )
        
        return response.status_code == 200
        
    except Exception:
        return False

def wp_refresh_token() -> bool:
    """
    Refresh WordPress JWT token if needed.
    
    Returns:
        True if token is valid or refreshed, False otherwise
    """
    try:
        # Check if we have a token and expiration time
        if "wp_token" not in st.session_state or "wp_token_expires" not in st.session_state:
            return False
            
        token = st.session_state.wp_token
        expires = st.session_state.wp_token_expires
        
        # Check if token is still valid (with 1 hour buffer)
        if datetime.now() < expires - timedelta(hours=1):
            return wp_validate_token(token)
            
        # Token is expiring soon or expired, need to refresh
        # Note: WordPress JWT plugin typically doesn't support refresh tokens
        # User will need to login again
        return False
        
    except Exception:
        return False

def wp_logout():
    """Clear WordPress authentication session."""
    if "wp_token" in st.session_state:
        del st.session_state.wp_token
    if "wp_token_expires" in st.session_state:
        del st.session_state.wp_token_expires
    if "wp_user" in st.session_state:
        del st.session_state.wp_user

def get_wp_headers() -> Dict[str, str]:
    """
    Get headers with WordPress JWT token for API requests.
    
    Returns:
        Dictionary with authorization headers
    """
    headers = {"Content-Type": "application/json"}
    
    if "wp_token" in st.session_state:
        headers["Authorization"] = f"Bearer {st.session_state.wp_token}"
        
    return headers
