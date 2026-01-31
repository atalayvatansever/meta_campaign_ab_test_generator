"""
Helper script to find your Ad Account ID
Run this FIRST before running the main campaign script
"""

from meta_ab_test_campaign import list_ad_accounts

# ============================================
# FILL IN YOUR META API CREDENTIALS
# ============================================

ACCESS_TOKEN = "your_access_token_here"
APP_ID = "your_app_id_here"
APP_SECRET = "your_app_secret_here"

# ============================================
# RUN THE SCRIPT
# ============================================

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("FINDING YOUR AD ACCOUNTS")
    print("=" * 60)
    print("\nSearching for ad accounts accessible with your token...")
    print("-" * 60)
    
    try:
        accounts = list_ad_accounts(ACCESS_TOKEN, APP_ID, APP_SECRET)
        
        if not accounts:
            print("\nNo ad accounts found!")
            print("This could mean:")
            print("- Your access token doesn't have ads_management permission")
            print("- You don't have access to any ad accounts")
            print("- Your token has expired")
        else:
            print(f"\n✓ Found {len(accounts)} ad account(s)")
            print("\nCopy the 'ID (use this)' value to your run_campaign.py file")
            
    except Exception as e:
        print("\n" + "=" * 60)
        print("ERROR OCCURRED")
        print("=" * 60)
        print(f"Error: {str(e)}")
        print("\nCommon issues:")
        print("- Access token is invalid or expired")
        print("- Access token doesn't have required permissions")
        print("- App ID or App Secret is incorrect")
        print("=" * 60)
