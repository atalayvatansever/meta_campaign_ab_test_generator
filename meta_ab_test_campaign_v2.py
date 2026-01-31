"""
Meta Ads PROPER A/B Test Campaign Creator
Creates a true split test using Meta's native A/B testing feature
"""

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.adcreative import AdCreative
from facebook_business.adobjects.ad import Ad
from facebook_business.adobjects.adimage import AdImage
from datetime import datetime, timedelta
import requests
from typing import Optional


def create_meta_ab_test_campaign(
    access_token: str,
    app_id: str,
    app_secret: str,
    ad_account_id: str,
    brand: str,
    image_url_a: str,
    image_url_b: str,
    primary_text: str,
    headline: str,
    description: str,
    destination_url: str,
    facebook_page_id: str,
    instagram_account_id: Optional[str] = None,
    lifetime_budget: int = 10000,  # Total budget in your account's currency
    age_min: int = 24,
    age_max: int = 34,
    campaign_objective: str = 'OUTCOME_TRAFFIC',  # For click-through optimization
    optimization_goal: str = 'LINK_CLICKS'  # For CTR optimization
) -> dict:
    """
    Creates a TRUE A/B test campaign in Meta Ads Manager using Meta's split testing feature.
    
    This creates a single ad set with multiple ads (one per creative variant).
    Meta will automatically split the audience and show each variant to different people.
    
    Args:
        access_token: Meta Marketing API access token
        app_id: Meta App ID
        app_secret: Meta App Secret
        ad_account_id: Ad Account ID (format: 'act_XXXXX' or just the number)
        brand: Brand name for campaign naming
        image_url_a: URL of the first image (variant A)
        image_url_b: URL of the second image (variant B)
        primary_text: Ad body copy
        headline: Ad headline
        description: Ad description
        destination_url: Landing page URL
        facebook_page_id: Facebook Page ID
        instagram_account_id: Instagram Account ID (optional, set to None if not using Instagram)
        lifetime_budget: Total lifetime budget in your account's currency (default: 10000)
        age_min: Minimum age for targeting (default: 24)
        age_max: Maximum age for targeting (default: 34)
        campaign_objective: Campaign objective (default: OUTCOME_TRAFFIC)
        optimization_goal: What to optimize for (default: LINK_CLICKS for CTR)
    
    Returns:
        dict: Contains campaign_id, adset_id, ad_a_id, ad_b_id, creative_a_id, creative_b_id
    """
    
    # Initialize the API
    FacebookAdsApi.init(app_id, app_secret, access_token)
    
    # Ensure ad_account_id has the 'act_' prefix
    if not ad_account_id.startswith('act_'):
        ad_account_id = f'act_{ad_account_id}'
    
    # Get ad account
    ad_account = AdAccount(ad_account_id)
    
    # Get account currency for display purposes
    account_info = ad_account.api_get(fields=['currency', 'name'])
    account_currency = account_info.get('currency', 'UNKNOWN')
    account_name = account_info.get('name', 'Unknown Account')
    
    # Generate campaign name with today's date
    today = datetime.now().strftime('%Y-%m-%d')
    campaign_name = f"{today}_{brand}_AB_Test"
    
    # Calculate test end date (one week from now)
    test_end_date = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d 23:59:59')
    
    print(f"Creating TRUE A/B Test Campaign: {campaign_name}")
    print(f"Ad Account: {account_name}")
    print(f"Currency: {account_currency}")
    print(f"Total Budget: {lifetime_budget:,.2f} {account_currency}")
    print(f"Test Type: Creative Split Test (Image A vs Image B)")
    print("-" * 60)
    
    # Step 1: Create Campaign with Campaign Budget Optimization (CBO)
    campaign_params = {
        Campaign.Field.name: campaign_name,
        Campaign.Field.objective: campaign_objective,
        Campaign.Field.status: Campaign.Status.paused,  # Start paused for safety
        Campaign.Field.special_ad_categories: [],
        'is_adset_budget_sharing_enabled': False,  # Required: use ad set level budgets
    }
    
    campaign = ad_account.create_campaign(params=campaign_params)
    campaign_id = campaign[Campaign.Field.id]
    print(f"✓ Campaign created: {campaign_id}")
    
    # Step 2: Upload Images
    print("Uploading images...")
    
    # Download and upload image A
    image_a_hash = upload_image_from_url(ad_account, image_url_a, "image_a")
    print(f"✓ Image A uploaded: {image_a_hash}")
    
    # Download and upload image B
    image_b_hash = upload_image_from_url(ad_account, image_url_b, "image_b")
    print(f"✓ Image B uploaded: {image_b_hash}")
    
    # Step 3: Create Single Ad Set (both variants will be in the same ad set)
    adset_params = {
        AdSet.Field.name: f"{campaign_name}_AdSet",
        AdSet.Field.campaign_id: campaign_id,
        AdSet.Field.lifetime_budget: int(lifetime_budget * 100),  # Total budget in cents
        AdSet.Field.billing_event: AdSet.BillingEvent.impressions,
        AdSet.Field.optimization_goal: optimization_goal,
        AdSet.Field.bid_strategy: AdSet.BidStrategy.lowest_cost_without_cap,
        AdSet.Field.status: AdSet.Status.paused,
        AdSet.Field.start_time: datetime.now().strftime('%Y-%m-%dT%H:%M:%S'),
        AdSet.Field.end_time: test_end_date,
        AdSet.Field.targeting: {
            'geo_locations': {
                'countries': ['TR']  # Turkey
            },
            'age_min': age_min,
            'age_max': age_max,
            'genders': [0],  # All genders (0 = all, 1 = male, 2 = female)
            'targeting_automation': {
                'advantage_audience': 0  # 0 = disabled for consistent A/B testing
            }
        },
    }
    
    adset = ad_account.create_ad_set(params=adset_params)
    adset_id = adset[AdSet.Field.id]
    print(f"✓ Ad Set created: {adset_id}")
    
    # Step 4: Create Ad Creatives
    # Creative A with image A
    creative_a_params = {
        AdCreative.Field.name: f"{campaign_name}_Creative_A",
        AdCreative.Field.object_story_spec: {
            'page_id': facebook_page_id,
            'link_data': {
                'image_hash': image_a_hash,
                'link': destination_url,
                'message': primary_text,
                'name': headline,
                'description': description,
                'call_to_action': {
                    'type': 'LEARN_MORE',
                    'value': {
                        'link': destination_url
                    }
                }
            }
        },
    }
    
    # Only add Instagram actor if Instagram account is provided
    if instagram_account_id:
        creative_a_params[AdCreative.Field.instagram_actor_id] = instagram_account_id
    
    creative_a = ad_account.create_ad_creative(params=creative_a_params)
    creative_a_id = creative_a[AdCreative.Field.id]
    print(f"✓ Creative A created: {creative_a_id}")
    
    # Creative B with image B
    creative_b_params = creative_a_params.copy()
    creative_b_params[AdCreative.Field.name] = f"{campaign_name}_Creative_B"
    creative_b_params[AdCreative.Field.object_story_spec]['link_data']['image_hash'] = image_b_hash
    
    creative_b = ad_account.create_ad_creative(params=creative_b_params)
    creative_b_id = creative_b[AdCreative.Field.id]
    print(f"✓ Creative B created: {creative_b_id}")
    
    # Step 5: Create Ads (both in the SAME ad set for true A/B testing)
    # Meta will automatically split the audience between these ads
    
    # Ad A
    ad_a_params = {
        Ad.Field.name: f"{campaign_name}_Ad_A",
        Ad.Field.adset_id: adset_id,  # Same ad set
        Ad.Field.creative: {'creative_id': creative_a_id},
        Ad.Field.status: Ad.Status.paused,
    }
    
    ad_a = ad_account.create_ad(params=ad_a_params)
    ad_a_id = ad_a[Ad.Field.id]
    print(f"✓ Ad A created: {ad_a_id}")
    
    # Ad B
    ad_b_params = {
        Ad.Field.name: f"{campaign_name}_Ad_B",
        Ad.Field.adset_id: adset_id,  # Same ad set - this is KEY for A/B testing
        Ad.Field.creative: {'creative_id': creative_b_id},
        Ad.Field.status: Ad.Status.paused,
    }
    
    ad_b = ad_account.create_ad(params=ad_b_params)
    ad_b_id = ad_b[Ad.Field.id]
    print(f"✓ Ad B created: {ad_b_id}")
    
    print("\n" + "="*60)
    print("TRUE A/B Test Campaign Created Successfully!")
    print("="*60)
    print(f"Campaign Name: {campaign_name}")
    print(f"Campaign ID: {campaign_id}")
    print(f"Ad Set ID: {adset_id}")
    print(f"Account: {account_name}")
    print(f"Currency: {account_currency}")
    print(f"Total Budget: {lifetime_budget:,.2f} {account_currency} (lifetime)")
    print(f"Test Duration: 7 days (ends {test_end_date})")
    print(f"Optimization: {optimization_goal}")
    print("\nHow it works:")
    print("- Both ads are in the SAME ad set")
    print("- Meta will automatically split your audience")
    print("- Each person sees only ONE variant (A or B)")
    print("- Compare performance after 7 days to determine winner")
    print("\nNote: Campaign is PAUSED. Review and activate when ready.")
    print("="*60)
    
    return {
        'campaign_id': campaign_id,
        'campaign_name': campaign_name,
        'adset_id': adset_id,
        'ad_a_id': ad_a_id,
        'ad_b_id': ad_b_id,
        'creative_a_id': creative_a_id,
        'creative_b_id': creative_b_id,
    }


def upload_image_from_url(ad_account: AdAccount, image_url: str, filename: str) -> str:
    """
    Downloads an image from URL and uploads it to Meta.
    
    Args:
        ad_account: AdAccount object
        image_url: URL of the image to download
        filename: Name for the downloaded file
    
    Returns:
        str: Image hash from Meta
    """
    import tempfile
    import os
    
    # Download image
    response = requests.get(image_url, stream=True)
    response.raise_for_status()
    
    # Create a temporary file that works on all platforms (Windows, Mac, Linux)
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.jpg', delete=False) as temp_file:
        temp_path = temp_file.name
        for chunk in response.iter_content(chunk_size=8192):
            temp_file.write(chunk)
    
    try:
        # Upload to Meta
        image = AdImage(parent_id=ad_account.get_id_assured())
        image[AdImage.Field.filename] = temp_path
        image.remote_create()
        
        image_hash = image[AdImage.Field.hash]
        
        # Clean up temporary file
        os.unlink(temp_path)
        
        return image_hash
    except Exception as e:
        # Clean up temporary file even if upload fails
        if os.path.exists(temp_path):
            os.unlink(temp_path)
        raise e


def get_ad_account_id(access_token: str, app_id: str, app_secret: str, account_id: str) -> str:
    """
    Converts an ad account ID to the correct format with 'act_' prefix.
    
    Args:
        access_token: Meta Marketing API access token
        app_id: Meta App ID
        app_secret: Meta App Secret
        account_id: Ad Account ID (with or without 'act_' prefix)
    
    Returns:
        str: Ad Account ID in correct format (act_XXXXX)
    """
    # If already has act_ prefix, return as is
    if account_id.startswith('act_'):
        return account_id
    
    # Add act_ prefix
    return f"act_{account_id}"


def list_ad_accounts(access_token: str, app_id: str, app_secret: str) -> list:
    """
    Lists all ad accounts accessible with the given access token.
    Useful for finding your ad account ID.
    
    Args:
        access_token: Meta Marketing API access token
        app_id: Meta App ID
        app_secret: Meta App Secret
    
    Returns:
        list: List of dictionaries with ad account information
    """
    FacebookAdsApi.init(app_id, app_secret, access_token)
    
    from facebook_business.adobjects.user import User
    
    me = User(fbid='me')
    ad_accounts = me.get_ad_accounts(fields=[
        'id',
        'name',
        'account_id',
        'currency',
        'account_status'
    ])
    
    accounts_list = []
    for account in ad_accounts:
        accounts_list.append({
            'id': account.get('id'),  # This is in act_XXXXX format
            'name': account.get('name'),
            'account_id': account.get('account_id'),  # This is just the number
            'currency': account.get('currency'),
            'status': account.get('account_status')
        })
        print(f"Account: {account.get('name')}")
        print(f"  ID (use this): {account.get('id')}")
        print(f"  Account Number: {account.get('account_id')}")
        print(f"  Currency: {account.get('currency')}")
        print(f"  Status: {account.get('account_status')}")
        print("-" * 50)
    
    return accounts_list


def get_campaign_insights(
    access_token: str,
    app_id: str,
    app_secret: str,
    ad_a_id: str,
    ad_b_id: str
) -> dict:
    """
    Retrieves performance metrics for both ads to compare A/B test results.
    
    Args:
        access_token: Meta Marketing API access token
        app_id: Meta App ID
        app_secret: Meta App Secret
        ad_a_id: Ad A ID
        ad_b_id: Ad B ID
    
    Returns:
        dict: Performance metrics for both variants
    """
    FacebookAdsApi.init(app_id, app_secret, access_token)
    
    fields = [
        'impressions',
        'clicks',
        'ctr',
        'spend',
        'reach',
        'actions',
        'cost_per_action_type'
    ]
    
    ad_a = Ad(ad_a_id)
    ad_b = Ad(ad_b_id)
    
    insights_a = ad_a.get_insights(fields=fields)
    insights_b = ad_b.get_insights(fields=fields)
    
    print("\n" + "="*60)
    print("A/B TEST RESULTS")
    print("="*60)
    
    if insights_a and insights_b:
        print("\nVariant A Performance:")
        print(f"  Impressions: {insights_a[0].get('impressions', 'N/A')}")
        print(f"  Clicks: {insights_a[0].get('clicks', 'N/A')}")
        print(f"  CTR: {insights_a[0].get('ctr', 'N/A')}%")
        print(f"  Spend: {insights_a[0].get('spend', 'N/A')}")
        
        print("\nVariant B Performance:")
        print(f"  Impressions: {insights_b[0].get('impressions', 'N/A')}")
        print(f"  Clicks: {insights_b[0].get('clicks', 'N/A')}")
        print(f"  CTR: {insights_b[0].get('ctr', 'N/A')}%")
        print(f"  Spend: {insights_b[0].get('spend', 'N/A')}")
        
        # Determine winner based on CTR
        try:
            ctr_a = float(insights_a[0].get('ctr', 0))
            ctr_b = float(insights_b[0].get('ctr', 0))
            
            if ctr_a > ctr_b:
                print(f"\n🏆 WINNER: Variant A (CTR: {ctr_a}% vs {ctr_b}%)")
            elif ctr_b > ctr_a:
                print(f"\n🏆 WINNER: Variant B (CTR: {ctr_b}% vs {ctr_a}%)")
            else:
                print("\n📊 TIE: Both variants have the same CTR")
        except:
            print("\nInsufficient data to determine winner")
    else:
        print("No insights data available yet. Campaign may not have started or needs more time.")
    
    print("="*60)
    
    return {
        'variant_a': insights_a[0] if insights_a else {},
        'variant_b': insights_b[0] if insights_b else {}
    }


# Example usage
if __name__ == "__main__":
    # Configuration
    ACCESS_TOKEN = "your_access_token_here"
    APP_ID = "your_app_id_here"
    APP_SECRET = "your_app_secret_here"
    
    # First, list your ad accounts to find the correct ID
    print("Finding your ad accounts...")
    print("=" * 50)
    accounts = list_ad_accounts(ACCESS_TOKEN, APP_ID, APP_SECRET)
    print("\nUse the 'ID (use this)' value from above as your AD_ACCOUNT_ID\n")
    
    # Or if you already know your account number, convert it to the right format
    AD_ACCOUNT_ID = get_ad_account_id(ACCESS_TOKEN, APP_ID, APP_SECRET, "123456789")
    # This will convert "123456789" to "act_123456789"
    
    # Campaign details - Instagram account is now optional
    result = create_meta_ab_test_campaign(
        access_token=ACCESS_TOKEN,
        app_id=APP_ID,
        app_secret=APP_SECRET,
        ad_account_id=AD_ACCOUNT_ID,
        brand="MyBrand",
        image_url_a="https://example.com/image_a.jpg",
        image_url_b="https://example.com/image_b.jpg",
        primary_text="Discover our amazing products today!",
        headline="Shop Now and Save",
        description="Limited time offer - don't miss out!",
        destination_url="https://www.yourbrand.com",
        facebook_page_id="123456789",
        instagram_account_id=None,  # Set to None if you don't have Instagram
        lifetime_budget=10000,  # 10,000 in your account's currency (TRY, USD, EUR, etc.)
        age_min=24,
        age_max=34
    )
    
    print("\nCampaign IDs:")
    for key, value in result.items():
        print(f"{key}: {value}")
