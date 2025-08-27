#!/usr/bin/env python3
"""
Test script for authentication functions
"""
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all authentication functions can be imported"""
    try:
        from utils.auth import (
            wp_login, wp_validate_token, wp_refresh_token, wp_logout, get_wp_headers,
            init_supabase, login, signup, logout, initialize_auth_state
        )
        print("✅ All authentication functions imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error during import: {e}")
        return False

def test_function_signatures():
    """Test that functions have the expected signatures"""
    try:
        from utils.auth import wp_login, login, signup
        
        # Test function signatures (this will fail if signatures are wrong)
        import inspect
        
        # WordPress login function
        wp_sig = inspect.signature(wp_login)
        assert len(wp_sig.parameters) == 2, "wp_login should have 2 parameters"
        
        # Supabase login function  
        login_sig = inspect.signature(login)
        assert len(login_sig.parameters) == 2, "login should have 2 parameters"
        
        # Supabase signup function
        signup_sig = inspect.signature(signup)
        assert len(signup_sig.parameters) == 2, "signup should have 2 parameters"
        
        print("✅ All function signatures are correct")
        return True
    except Exception as e:
        print(f"❌ Function signature test failed: {e}")
        return False

def test_config_handling():
    """Test that configuration is handled properly"""
    try:
        from utils.config import get_config
        
        # This should not fail even without secrets
        config = get_config()
        print("✅ Configuration handling works (may show warnings about missing secrets)")
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Authentication System")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Function Signature Test", test_function_signatures),
        ("Configuration Test", test_config_handling),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All authentication tests passed!")
        return True
    else:
        print("⚠️  Some tests failed. Check the output above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

