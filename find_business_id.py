"""
Helper script to find your Business Manager ID
Run this to get your Business ID needed for Ad Study creation
"""

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.user import User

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
    print("FINDING YOUR BUSINESS MANAGER ID")
    print("=" * 60)
    
    try:
        FacebookAdsApi.init(APP_ID, APP_SECRET, ACCESS_TOKEN)
        
        # Method 1: Get businesses from user
        print("\nMethod 1: Checking user's businesses...")
        me = User(fbid='me')
        
        try:
            businesses = me.get_businesses(fields=['id', 'name'])
            
            if businesses:
                print(f"\n✓ Found {len(businesses)} Business Manager(s):\n")
                for business in businesses:
                    print(f"Business Name: {business.get('name')}")
                    print(f"Business ID: {business.get('id')}  <-- USE THIS")
                    print("-" * 60)
            else:
                print("⚠ No businesses found via user endpoint")
        except Exception as e:
            print(f"⚠ Method 1 failed: {str(e)}")
        
        # Method 2: Get business from ad account
        print("\nMethod 2: Checking ad account's business...")
        from facebook_business.adobjects.adaccount import AdAccount
        
        # You need to fill in your ad account ID here
        ad_account_id = input("\nEnter your Ad Account ID (e.g., act_123456789 or just 123456789): ").strip()
        
        if not ad_account_id.startswith('act_'):
            ad_account_id = f'act_{ad_account_id}'
        
        try:
            ad_account = AdAccount(ad_account_id)
            account_info = ad_account.api_get(fields=['business'])
            
            business = account_info.get('business')
            if business:
                print(f"\n✓ Found Business via Ad Account:")
                print(f"Business ID: {business.get('id')}  <-- USE THIS")
                print(f"Business Name: {business.get('name', 'N/A')}")
                print("-" * 60)
            else:
                print("⚠ No business associated with this ad account")
        except Exception as e:
            print(f"⚠ Method 2 failed: {str(e)}")
        
        # Method 3: Manual instructions
        print("\n" + "=" * 60)
        print("If neither method worked, get it manually:")
        print("=" * 60)
        print("\n1. Go to: https://business.facebook.com/settings")
        print("2. Look at the URL in your browser")
        print("3. The Business ID is the number after '/settings/'")
        print("   Example: https://business.facebook.com/settings/123456789")
        print("   Your Business ID would be: 123456789")
        print("\nOR")
        print("\n1. Go to: https://business.facebook.com/settings/info")
        print("2. Your Business ID is shown on that page")
        print("=" * 60)
            
    except Exception as e:
        print("\n" + "=" * 60)
        print("ERROR OCCURRED")
        print("=" * 60)
        print(f"Error: {str(e)}")
        print("\nGet your Business ID manually:")
        print("1. Go to: https://business.facebook.com/settings")
        print("2. The ID is in the URL or on the Business Info page")
        print("=" * 60)
