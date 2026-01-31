"""
Meta Ads PROPER A/B Test Campaign Creator - Version 3
Creates a true split test using Meta's Ad Study API
"""

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.adcreative import AdCreative
from facebook_business.adobjects.ad import Ad
from facebook_business.adobjects.adimage import AdImage
from facebook_business.adobjects.adstudy import AdStudy
from datetime import datetime, timedelta
import requests
from typing import Optional


def create_meta_ab_test_campaign(
    access_token: str,
    app_id: str,
    app_secret: str,
    ad_account_id: str,
    business_id: str,  # NEW: Business ID for Ad Study creation
    brand: str,
    image_url_a: str,
    image_url_b: str,
    primary_text: str,
    headline: str,
    description: str,
    destination_url: str,
    facebook_page_id: str,
    instagram_account_id: Optional[str] = None,
    lifetime_budget: int = 10000,
    age_min: int = 24,
    age_max: int = 34,
    campaign_objective: str = 'OUTCOME_TRAFFIC',
    optimization_goal: str = 'LINK_CLICKS'
) -> dict:
    """
    Creates a TRUE A/B test campaign using Meta's Ad Study (Split Test) API.
    
    This creates:
    1. A campaign
    2. Two separate ad sets (Cell A and Cell B) 
    3. An Ad Study that links them in a 50/50 split test
    4. Ensures no audience overlap between variants
    
    Args:
        access_token: Meta Marketing API access token
        app_id: Meta App ID
        app_secret: Meta App Secret
        ad_account_id: Ad Account ID
        business_id: Business Manager ID (required for Ad Study creation)
        brand: Brand name for campaign naming
        image_url_a: URL of the first image (variant A)
        image_url_b: URL of the second image (variant B)
        primary_text: Ad body copy
        headline: Ad headline
        description: Ad description
        destination_url: Landing page URL
        facebook_page_id: Facebook Page ID
        instagram_account_id: Instagram Account ID (optional)
        lifetime_budget: Total lifetime budget in your account's currency
        age_min: Minimum age for targeting (default: 24)
        age_max: Maximum age for targeting (default: 34)
        campaign_objective: Campaign objective
        optimization_goal: What to optimize for
    
    Returns:
        dict: Contains campaign_id, study_id, adset_a_id, adset_b_id, ad_a_id, ad_b_id
    """
    
    # Initialize the API
    FacebookAdsApi.init(app_id, app_secret, access_token)
    
    # Ensure ad_account_id has the 'act_' prefix
    if not ad_account_id.startswith('act_'):
        ad_account_id = f'act_{ad_account_id}'
    
    # Get ad account
    ad_account = AdAccount(ad_account_id)
    
    # Get account currency
    account_info = ad_account.api_get(fields=['currency', 'name'])
    account_currency = account_info.get('currency', 'UNKNOWN')
    account_name = account_info.get('name', 'Unknown Account')
    
    # Budget per variant (50/50 split)
    budget_per_variant = lifetime_budget / 2
    
    # Generate campaign name
    today = datetime.now().strftime('%Y-%m-%d')
    campaign_name = f"{today}_{brand}_SplitTest"
    
    # Test end date (7 days)
    test_end_date = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d 23:59:59')
    
    print(f"Creating TRUE Split Test Campaign: {campaign_name}")
    print(f"Ad Account: {account_name}")
    print(f"Currency: {account_currency}")
    print(f"Total Budget: {lifetime_budget:,.2f} {account_currency}")
    print(f"Budget per variant: {budget_per_variant:,.2f} {account_currency}")
    print(f"Test Type: 50/50 Split Test with Ad Study")
    print("-" * 60)
    
    # Step 1: Create Campaign
    campaign_params = {
        Campaign.Field.name: campaign_name,
        Campaign.Field.objective: campaign_objective,
        Campaign.Field.status: Campaign.Status.paused,
        Campaign.Field.special_ad_categories: [],
        'is_adset_budget_sharing_enabled': False,
    }
    
    campaign = ad_account.create_campaign(params=campaign_params)
    campaign_id = campaign[Campaign.Field.id]
    print(f"✓ Campaign created: {campaign_id}")
    
    # Step 2: Upload Images
    print("Uploading images...")
    image_a_hash = upload_image_from_url(ad_account, image_url_a, "image_a")
    print(f"✓ Image A uploaded: {image_a_hash}")
    
    image_b_hash = upload_image_from_url(ad_account, image_url_b, "image_b")
    print(f"✓ Image B uploaded: {image_b_hash}")
    
    # Step 3: Create Two Ad Sets (Cell A and Cell B for the split test)
    # Ad Set A (Control/Variant A)
    adset_a_params = {
        AdSet.Field.name: f"{campaign_name}_Cell_A",
        AdSet.Field.campaign_id: campaign_id,
        AdSet.Field.lifetime_budget: int(budget_per_variant * 100),
        AdSet.Field.billing_event: AdSet.BillingEvent.impressions,
        AdSet.Field.optimization_goal: optimization_goal,
        AdSet.Field.bid_strategy: AdSet.BidStrategy.lowest_cost_without_cap,
        AdSet.Field.status: AdSet.Status.paused,
        AdSet.Field.start_time: datetime.now().strftime('%Y-%m-%dT%H:%M:%S'),
        AdSet.Field.end_time: test_end_date,
        AdSet.Field.targeting: {
            'geo_locations': {'countries': ['TR']},
            'age_min': age_min,
            'age_max': age_max,
            'genders': [0],
            'targeting_automation': {'advantage_audience': 0}
        },
    }
    
    adset_a = ad_account.create_ad_set(params=adset_a_params)
    adset_a_id = adset_a[AdSet.Field.id]
    print(f"✓ Ad Set A (Cell A) created: {adset_a_id}")
    
    # Ad Set B (Variant B)
    adset_b_params = adset_a_params.copy()
    adset_b_params[AdSet.Field.name] = f"{campaign_name}_Cell_B"
    
    adset_b = ad_account.create_ad_set(params=adset_b_params)
    adset_b_id = adset_b[AdSet.Field.id]
    print(f"✓ Ad Set B (Cell B) created: {adset_b_id}")
    
    # Step 4: Create Ad Creatives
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
                    'value': {'link': destination_url}
                }
            }
        },
    }
    
    if instagram_account_id:
        creative_a_params[AdCreative.Field.instagram_actor_id] = instagram_account_id
    
    creative_a = ad_account.create_ad_creative(params=creative_a_params)
    creative_a_id = creative_a[AdCreative.Field.id]
    print(f"✓ Creative A created: {creative_a_id}")
    
    # Creative B
    creative_b_params = creative_a_params.copy()
    creative_b_params[AdCreative.Field.name] = f"{campaign_name}_Creative_B"
    creative_b_params[AdCreative.Field.object_story_spec]['link_data']['image_hash'] = image_b_hash
    
    creative_b = ad_account.create_ad_creative(params=creative_b_params)
    creative_b_id = creative_b[AdCreative.Field.id]
    print(f"✓ Creative B created: {creative_b_id}")
    
    # Step 5: Create Ads
    ad_a_params = {
        Ad.Field.name: f"{campaign_name}_Ad_A",
        Ad.Field.adset_id: adset_a_id,
        Ad.Field.creative: {'creative_id': creative_a_id},
        Ad.Field.status: Ad.Status.paused,
    }
    
    ad_a = ad_account.create_ad(params=ad_a_params)
    ad_a_id = ad_a[Ad.Field.id]
    print(f"✓ Ad A created: {ad_a_id}")
    
    ad_b_params = {
        Ad.Field.name: f"{campaign_name}_Ad_B",
        Ad.Field.adset_id: adset_b_id,
        Ad.Field.creative: {'creative_id': creative_b_id},
        Ad.Field.status: Ad.Status.paused,
    }
    
    ad_b = ad_account.create_ad(params=ad_b_params)
    ad_b_id = ad_b[Ad.Field.id]
    print(f"✓ Ad B created: {ad_b_id}")
    
    # Step 6: Create Ad Study (Split Test)
    print("\nCreating Ad Study (Split Test)...")
    print(f"Using Business ID: {business_id}")
    
    study_params = {
        AdStudy.Field.name: f"{campaign_name}_Study",
        AdStudy.Field.type: 'SPLIT_TEST',
        AdStudy.Field.description: f'50/50 split test: Image A vs Image B',
        AdStudy.Field.start_time: int(datetime.now().timestamp()),  # Unix timestamp
        AdStudy.Field.end_time: int((datetime.now() + timedelta(days=7)).timestamp()),  # Unix timestamp
        AdStudy.Field.cells: [
            {
                'name': 'Cell A - Image Variant A',
                'adsets': [adset_a_id],
                'treatment_percentage': 50,  # 50% of audience
            },
            {
                'name': 'Cell B - Image Variant B',
                'adsets': [adset_b_id],
                'treatment_percentage': 50,  # 50% of audience
            }
        ],
        AdStudy.Field.objectives: [
            {
                'name': 'Primary',
                'type': 'CONVERSIONS',  # Must be CONVERSIONS (not CLICK)
                'is_primary': True,
            }
        ],
    }
    
    try:
        # Create Ad Study using Business ID (not ad account ID)
        study = AdStudy(parent_id=business_id)
        study.update(study_params)
        study.remote_create()
        study_id = study[AdStudy.Field.id]
        print(f"✓ Ad Study created: {study_id}")
        study_created = True
    except Exception as e:
        print(f"⚠ Warning: Could not create Ad Study with SDK: {str(e)}")
        print("⚠ Trying direct API call...")
        
        try:
            # Alternative: Use the API endpoint directly with Business ID
            import json
            url = f"https://graph.facebook.com/v19.0/{business_id}/ad_studies"
            params = {
                'access_token': access_token,
                'name': study_params[AdStudy.Field.name],
                'type': study_params[AdStudy.Field.type],
                'description': study_params[AdStudy.Field.description],
                'start_time': study_params[AdStudy.Field.start_time],
                'end_time': study_params[AdStudy.Field.end_time],
                'cells': json.dumps(study_params[AdStudy.Field.cells]),
                'objectives': json.dumps(study_params[AdStudy.Field.objectives]),
            }
            
            response = requests.post(url, data=params)
            
            if response.status_code == 200:
                result = response.json()
                study_id = result.get('id')
                print(f"✓ Ad Study created via API: {study_id}")
                study_created = True
            else:
                print(f"⚠ Warning: Could not create Ad Study via API:")
                print(f"   Status: {response.status_code}")
                print(f"   Response: {response.text}")
                print("⚠ The ad sets are created and will work, but won't have formal split test tracking")
                print("⚠ You can still compare results manually, but there may be audience overlap")
                study_id = None
                study_created = False
        except Exception as e2:
            print(f"⚠ Alternative method also failed: {str(e2)}")
            print("⚠ The ad sets are created and will work, but won't have formal split test tracking")
            print("⚠ You can still compare results manually, but there may be audience overlap")
            study_id = None
            study_created = False
    
    print("\n" + "="*60)
    print("Split Test Campaign Created!")
    print("="*60)
    print(f"Campaign Name: {campaign_name}")
    print(f"Campaign ID: {campaign_id}")
    if study_created:
        print(f"Ad Study ID: {study_id}")
    print(f"Ad Set A (Cell A) ID: {adset_a_id}")
    print(f"Ad Set B (Cell B) ID: {adset_b_id}")
    print(f"Account: {account_name}")
    print(f"Currency: {account_currency}")
    print(f"Total Budget: {lifetime_budget:,.2f} {account_currency}")
    print(f"Budget per variant: {budget_per_variant:,.2f} {account_currency}")
    print(f"Test Duration: 7 days (ends {test_end_date})")
    print(f"Optimization: {optimization_goal}")
    
    if study_created:
        print("\n✓ TRUE Split Test Structure:")
        print("  - Cell A gets 50% of audience (sees Image A)")
        print("  - Cell B gets 50% of audience (sees Image B)")
        print("  - No audience overlap (each person sees only one variant)")
        print("  - Ad Study tracks results and statistical significance")
    else:
        print("\n⚠ Manual A/B Test Structure:")
        print("  - Two ad sets running in parallel")
        print("  - May have some audience overlap")
        print("  - You can compare results manually after 7 days")
    
    print("\nNote: Campaign is PAUSED. Review and activate when ready.")
    print("="*60)
    
    return {
        'campaign_id': campaign_id,
        'campaign_name': campaign_name,
        'study_id': study_id,
        'adset_a_id': adset_a_id,
        'adset_b_id': adset_b_id,
        'ad_a_id': ad_a_id,
        'ad_b_id': ad_b_id,
        'creative_a_id': creative_a_id,
        'creative_b_id': creative_b_id,
    }


def upload_image_from_url(ad_account: AdAccount, image_url: str, filename: str) -> str:
    """Downloads an image from URL and uploads it to Meta."""
    import tempfile
    import os
    
    response = requests.get(image_url, stream=True)
    response.raise_for_status()
    
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.jpg', delete=False) as temp_file:
        temp_path = temp_file.name
        for chunk in response.iter_content(chunk_size=8192):
            temp_file.write(chunk)
    
    try:
        image = AdImage(parent_id=ad_account.get_id_assured())
        image[AdImage.Field.filename] = temp_path
        image.remote_create()
        image_hash = image[AdImage.Field.hash]
        os.unlink(temp_path)
        return image_hash
    except Exception as e:
        if os.path.exists(temp_path):
            os.unlink(temp_path)
        raise e


def get_ad_account_id(access_token: str, app_id: str, app_secret: str, account_id: str) -> str:
    """Converts an ad account ID to the correct format with 'act_' prefix."""
    if account_id.startswith('act_'):
        return account_id
    return f"act_{account_id}"


def list_ad_accounts(access_token: str, app_id: str, app_secret: str) -> list:
    """Lists all ad accounts accessible with the given access token."""
    FacebookAdsApi.init(app_id, app_secret, access_token)
    from facebook_business.adobjects.user import User
    
    me = User(fbid='me')
    ad_accounts = me.get_ad_accounts(fields=['id', 'name', 'account_id', 'currency', 'account_status'])
    
    accounts_list = []
    for account in ad_accounts:
        accounts_list.append({
            'id': account.get('id'),
            'name': account.get('name'),
            'account_id': account.get('account_id'),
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


def get_study_results(
    access_token: str,
    app_id: str,
    app_secret: str,
    study_id: str
) -> dict:
    """
    Retrieves results from the Ad Study.
    
    Args:
        access_token: Meta Marketing API access token
        app_id: Meta App ID
        app_secret: Meta App Secret
        study_id: Ad Study ID
    
    Returns:
        dict: Study results including winner and statistical data
    """
    FacebookAdsApi.init(app_id, app_secret, access_token)
    
    study = AdStudy(study_id)
    
    # Get study details
    study_data = study.api_get(fields=[
        'name',
        'type',
        'cells',
        'objectives',
        'observation_end_time',
    ])
    
    print("\n" + "="*60)
    print("SPLIT TEST RESULTS")
    print("="*60)
    print(f"Study: {study_data.get('name')}")
    print(f"Type: {study_data.get('type')}")
    print(f"End Time: {study_data.get('observation_end_time')}")
    print("\nCells:")
    
    cells = study_data.get('cells', [])
    for i, cell in enumerate(cells):
        print(f"\n  Cell {i+1}: {cell.get('name')}")
        print(f"    Treatment %: {cell.get('treatment_percentage')}%")
        print(f"    Ad Sets: {cell.get('adsets')}")
    
    print("="*60)
    
    return study_data


# Example usage
if __name__ == "__main__":
    ACCESS_TOKEN = "your_access_token_here"
    APP_ID = "your_app_id_here"
    APP_SECRET = "your_app_secret_here"
    BUSINESS_ID = "your_business_id_here"  # NEW: Your Business Manager ID
    
    result = create_meta_ab_test_campaign(
        access_token=ACCESS_TOKEN,
        app_id=APP_ID,
        app_secret=APP_SECRET,
        ad_account_id="123456789",
        business_id=BUSINESS_ID,  # NEW: Business ID required for Ad Study
        brand="MyBrand",
        image_url_a="https://example.com/image_a.jpg",
        image_url_b="https://example.com/image_b.jpg",
        primary_text="Discover our amazing products today!",
        headline="Shop Now and Save",
        description="Limited time offer - don't miss out!",
        destination_url="https://www.yourbrand.com",
        facebook_page_id="123456789",
        instagram_account_id=None,
        lifetime_budget=10000,
        age_min=24,
        age_max=34
    )
    
    print("\nCampaign Details:")
    for key, value in result.items():
        print(f"{key}: {value}")
