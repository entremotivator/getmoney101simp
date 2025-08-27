import streamlit as st
import time
from datetime import datetime, timezone
from typing import Dict, Optional

# ------------------------
# Page Configuration
# ------------------------
st.set_page_config(
    page_title="Real Estate Intelligence Portal",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 10px;
    color: white;
    text-align: center;
    margin-bottom: 2rem;
}
.metric-card {
    background: white;
    padding: 1rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    border-left: 4px solid #667eea;
}
.property-card {
    background: #f8f9fa;
    padding: 1.5rem;
    border-radius: 12px;
    margin: 1rem 0;
    border: 1px solid #e9ecef;
}
.status-badge {
    padding: 0.25rem 0.75rem;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
}
.success-badge { background: #d4edda; color: #155724; }
.warning-badge { background: #fff3cd; color: #856404; }
.danger-badge { background: #f8d7da; color: #721c24; }
</style>
""", unsafe_allow_html=True)

# ------------------------
# Import utilities (safe imports)
# ------------------------
try:
    from utils.auth import wp_login, init_supabase, login, signup, initialize_auth_state
    from utils.config import get_config
except ImportError as e:
    st.error(f"Failed to import authentication utilities: {e}")
    st.stop()

# ------------------------
# Global Initialization
# ------------------------
try:
    supabase = init_supabase()
    config = get_config()
except Exception as e:
    st.warning(f"Configuration warning: {e}")
    supabase = None
    config = None

# ------------------------
# Main Application
# ------------------------
def main():
    """Main application function"""
    try:
        # Initialize authentication states
        initialize_auth_state()
        
        # Initialize session state
        if "wp_user" not in st.session_state:
            st.session_state.wp_user = None
        if "selected_property" not in st.session_state:
            st.session_state.selected_property = None
        if "auth_method" not in st.session_state:
            st.session_state.auth_method = None

        # Header
        st.markdown("""
        <div class="main-header">
            <h1>🏡 Real Estate Intelligence Portal</h1>
            <p>Comprehensive property analysis and investment management platform</p>
        </div>
        """, unsafe_allow_html=True)

        # Authentication check - support both WordPress and Supabase
        is_wp_authenticated = st.session_state.wp_user is not None
        is_supabase_authenticated = st.session_state.user is not None
        
        if not is_wp_authenticated and not is_supabase_authenticated:
            display_login_page()
        else:
            display_main_application()
            
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.write("Falling back to login page...")
        display_login_page()

# ------------------------
# Login Page
# ------------------------
def display_login_page():
    """Display login interface with both WordPress and Supabase options"""
    try:
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("""
            <div style="background: white; padding: 2rem; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <h2 style="text-align: center; color: #333; margin-bottom: 2rem;">🔑 Account Access</h2>
            </div>
            """, unsafe_allow_html=True)

            # Authentication method tabs
            tab1, tab2 = st.tabs(["🏢 WordPress Login", "🔐 Supabase Login"])
            
            with tab1:
                st.markdown("### WordPress Authentication")
                with st.form("wp_login_form"):
                    username = st.text_input("📧 WordPress Username/Email", placeholder="Enter your username or email")
                    password = st.text_input("🔐 Password", type="password", placeholder="Enter your password")
                    login_submitted = st.form_submit_button("🚀 WordPress Login", use_container_width=True)

                    if login_submitted and username and password:
                        try:
                            wp_user = wp_login(username, password)
                            if wp_user:
                                st.session_state.wp_user = wp_user
                                st.session_state.auth_method = "wordpress"
                                st.success("✅ WordPress login successful! Redirecting...")
                                time.sleep(1)
                                st.rerun()
                        except Exception as e:
                            st.error(f"WordPress login error: {e}")
            
            with tab2:
                st.markdown("### Supabase Authentication")
                
                # Sub-tabs for login and signup
                login_tab, signup_tab = st.tabs(["Login", "Sign Up"])
                
                with login_tab:
                    with st.form("supabase_login_form"):
                        email = st.text_input("📧 Email", placeholder="Enter your email")
                        password = st.text_input("🔐 Password", type="password", placeholder="Enter your password")
                        supabase_login_submitted = st.form_submit_button("🚀 Supabase Login", use_container_width=True)
                        
                        if supabase_login_submitted and email and password:
                            try:
                                user = login(email, password)
                                if user:
                                    st.session_state.auth_method = "supabase"
                                    st.success("✅ Supabase login successful! Redirecting...")
                                    time.sleep(1)
                                    st.rerun()
                            except Exception as e:
                                st.error(f"Supabase login error: {e}")
                
                with signup_tab:
                    with st.form("supabase_signup_form"):
                        email = st.text_input("📧 Email", key="signup_email", placeholder="Enter your email")
                        password = st.text_input("🔐 Password", type="password", key="signup_password", placeholder="Enter your password")
                        confirm_password = st.text_input("🔐 Confirm Password", type="password", placeholder="Confirm your password")
                        signup_submitted = st.form_submit_button("🚀 Create Account", use_container_width=True)
                        
                        if signup_submitted and email and password:
                            if password != confirm_password:
                                st.error("Passwords do not match!")
                            elif len(password) < 6:
                                st.error("Password must be at least 6 characters long!")
                            else:
                                try:
                                    user = signup(email, password)
                                    if user:
                                        st.session_state.auth_method = "supabase"
                                        st.success("✅ Account created and logged in! Redirecting...")
                                        time.sleep(1)
                                        st.rerun()
                                except Exception as e:
                                    st.error(f"Supabase signup error: {e}")

            st.markdown("""
            <div style="text-align: center; margin-top: 2rem; color: #666;">
                <p>🔒 Choose your preferred authentication method</p>
                <p><strong>WordPress:</strong> Use your existing WordPress credentials</p>
                <p><strong>Supabase:</strong> Create a new account or use Supabase credentials</p>
            </div>
            """, unsafe_allow_html=True)
    
    except Exception as e:
        st.error(f"Login page error: {e}")
        # Fallback simple login
        st.markdown("## 🔑 Simple Login (Fallback)")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            if username and password:
                st.session_state.wp_user = {"user_id": "fallback", "user_email": username}
                st.rerun()

# ------------------------
# Main Application Interface
# ------------------------
def display_main_application():
    """Display main application interface"""
    try:
        # Determine which authentication method is active and get user info
        auth_method = st.session_state.get("auth_method", "wordpress")
        
        if auth_method == "wordpress" and st.session_state.wp_user:
            current_user = st.session_state.wp_user
            user_id = current_user["user_id"]
            user_email = current_user["user_email"]
            user_display_name = current_user.get("user_display_name", user_email)
        elif auth_method == "supabase" and st.session_state.user:
            current_user = st.session_state.user
            user_id = str(current_user.id)
            user_email = current_user.email
            user_display_name = user_email
        else:
            # Fallback - shouldn't happen but handle gracefully
            st.error("Authentication error. Please log in again.")
            st.session_state.wp_user = None
            st.session_state.user = None
            st.rerun()
            return

        # Sidebar
        with st.sidebar:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 1rem; border-radius: 10px; color: white; margin-bottom: 1rem;">
                <h4 style="margin: 0;">👋 Welcome back!</h4>
                <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">{user_display_name}</p>
                <p style="margin: 0.2rem 0 0 0; opacity: 0.7; font-size: 0.8rem;">via {auth_method.title()}</p>
            </div>
            """ , unsafe_allow_html=True)

            # API Usage (with error handling)
            try:
                from utils.usage import get_user_usage
                usage_data = get_user_usage(user_id)
                usage_pct = (usage_data['current_month'] / usage_data['limit']) * 100
                st.markdown("### 📊 API Usage This Month")
                st.progress(usage_pct / 100)
                st.write(f"{usage_data['current_month']}/{usage_data['limit']} calls ({usage_pct:.1f}%)")
                if usage_data.get('by_type'):
                    st.write("**By Type:**")
                    for query_type, count in usage_data['by_type'].items():
                        st.write(f"• {query_type}: {count}")
            except Exception as e:
                st.warning("Could not load usage data")
                usage_data = {'current_month': 0, 'limit': 1000}

            st.markdown("---")

            # Navigation
            page = st.selectbox(
                "🧭 Navigation",
                ["🏠 Property Search", "📊 Portfolio", "🛒 Orders", "📈 Market Analysis", "⚙️ Settings"]
            )
            st.markdown("---")

            if st.button("🔓 Logout", use_container_width=True):
                # Clear both authentication states
                if auth_method == "wordpress":
                    try:
                        from utils.auth import wp_logout
                        wp_logout()
                    except:
                        st.session_state.wp_user = None
                else:
                    try:
                        from utils.auth import logout
                        logout()
                    except:
                        st.session_state.user = None
                st.rerun()

        # Main content (with lazy imports to avoid blocking login page)
        try:
            if page == "🏠 Property Search":
                from pages.property_search import display_property_search
                display_property_search(user_id, usage_data)
            elif page == "📊 Portfolio":
                from pages.portfolio import display_portfolio_page
                display_portfolio_page(user_id)
            elif page == "🛒 Orders":
                from pages.orders import display_orders_page
                display_orders_page(user_id)
            elif page == "📈 Market Analysis":
                from pages.market_analysis import market_analysis_page
                market_analysis_page()
            elif page == "⚙️ Settings":
                from pages.settings import display_settings_page
                display_settings_page(user_id)
        except Exception as e:
            st.error(f"Page loading error: {e}")
            st.write("Some features may not be available due to configuration issues.")
            
    except Exception as e:
        st.error(f"Main application error: {e}")
        if st.button("Return to Login"):
            st.session_state.wp_user = None
            st.session_state.user = None
            st.rerun()

# ------------------------
# Run App
# ------------------------
if __name__ == "__main__":
    main()
