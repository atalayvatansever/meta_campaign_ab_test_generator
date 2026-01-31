"""
Simple runner script for creating Meta A/B test campaigns
Fill in your actual values below and run this file
"""

from meta_ab_test_campaign_v3 import create_meta_ab_test_campaign

# ============================================
# FILL IN YOUR DETAILS BELOW
# ============================================

# Meta API Credentials
ACCESS_TOKEN = "your_access_token_here"
APP_ID = "your_app_id_here"
APP_SECRET = "your_app_secret_here"

# Business Manager ID (required for Ad Study / Split Test)
BUSINESS_ID = "your_business_id_here"  # Find this in Business Settings

# Ad Account (just the number, script will add 'act_' automatically)
AD_ACCOUNT_ID = "123456789"  # Your ad account number

# Campaign Details
BRAND = "MyBrand"  # Your brand name
IMAGE_URL_A = "https://example.com/image_a.jpg"  # URL to first image
IMAGE_URL_B = "https://example.com/image_b.jpg"  # URL to second image

# Ad Copy
PRIMARY_TEXT = "Discover our amazing products today!"
HEADLINE = "Shop Now and Save"
DESCRIPTION = "Limited time offer - don't miss out!"
DESTINATION_URL = "https://www.yourbrand.com"

# Facebook & Instagram
FACEBOOK_PAGE_ID = "123456789"  # Your Facebook Page ID
INSTAGRAM_ACCOUNT_ID = None  # Set to None if you don't have Instagram, or "987654321" if you do

# Budget & Targeting
LIFETIME_BUDGET = 10000  # Total budget in your account's currency
AGE_MIN = 24
AGE_MAX = 34

# ============================================
# RUN THE CAMPAIGN CREATION
# ============================================

if __name__ == "__main__":
    print("Starting campaign creation...")
    print("=" * 60)
    
    try:
        result = create_meta_ab_test_campaign(
            access_token=ACCESS_TOKEN,
            app_id=APP_ID,
            app_secret=APP_SECRET,
            ad_account_id=AD_ACCOUNT_ID,
            business_id=BUSINESS_ID,  # NEW: Required for Ad Study
            brand=BRAND,
            image_url_a=IMAGE_URL_A,
            image_url_b=IMAGE_URL_B,
            primary_text=PRIMARY_TEXT,
            headline=HEADLINE,
            description=DESCRIPTION,
            destination_url=DESTINATION_URL,
            facebook_page_id=FACEBOOK_PAGE_ID,
            instagram_account_id=INSTAGRAM_ACCOUNT_ID,
            lifetime_budget=LIFETIME_BUDGET,
            age_min=AGE_MIN,
            age_max=AGE_MAX
        )
        
        print("\n" + "=" * 60)
        print("SUCCESS! Campaign Created")
        print("=" * 60)
        print("\nImportant IDs (save these):")
        print(f"Campaign ID: {result['campaign_id']}")
        print(f"Ad Set A ID: {result['adset_a_id']}")
        print(f"Ad Set B ID: {result['adset_b_id']}")
        print(f"Ad A ID: {result['ad_a_id']}")
        print(f"Ad B ID: {result['ad_b_id']}")
        print("\nNext Steps:")
        print("1. Go to Meta Ads Manager")
        print("2. Review your campaign")
        print("3. Activate it when ready")
        print("=" * 60)
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("ERROR OCCURRED")
        print("=" * 60)
        print(f"Error: {str(e)}")
        print("\nCommon issues:")
        print("- Check your access token is valid")
        print("- Verify your Ad Account ID is correct")
        print("- Ensure Facebook Page ID is correct")
        print("- Make sure image URLs are publicly accessible")
        print("=" * 60)
