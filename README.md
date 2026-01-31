# Meta Ads A/B Test Campaign Creator

Automated Python script to create A/B test campaigns in Meta Business Manager with two image variants.

## Features

- ✅ Creates campaigns with automated naming: `{date}_{brand}`
- ✅ 50/50 split budget between two variants (5,000 TRY each)
- ✅ Lifetime budget: 10,000 TRY
- ✅ Test duration: 7 days
- ✅ Turkey geo-targeting
- ✅ Age range: 24-34 (customizable)
- ✅ Optimized for Click-Through Rate (CTR)
- ✅ Supports both Facebook and Instagram placements

## Prerequisites

### 1. Meta Developer Account Setup

1. Go to [Meta for Developers](https://developers.facebook.com/)
2. Create a Meta App or use an existing one
3. Add the **Marketing API** product to your app
4. Note down your:
   - App ID
   - App Secret

### 2. Get Access Token

You need a User Access Token with the following permissions:
- `ads_management`
- `pages_read_engagement`
- `pages_manage_ads`
- `instagram_basic`
- `instagram_manage_insights`

**To generate an access token:**

1. Go to [Meta Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app
3. Add the required permissions
4. Click "Generate Access Token"
5. For production, convert this to a long-lived token (60 days) or use OAuth flow

**To get a long-lived token:**
```bash
curl -i -X GET "https://graph.facebook.com/v18.0/oauth/access_token?grant_type=fb_exchange_token&client_id={APP_ID}&client_secret={APP_SECRET}&fb_exchange_token={SHORT_LIVED_TOKEN}"
```

### 3. Get Required IDs

**Ad Account ID:**
- Go to [Meta Business Settings](https://business.facebook.com/settings/)
- Click "Accounts" → "Ad Accounts"
- Your Ad Account ID might be shown as just numbers (e.g., `123456789`)
- The script will automatically add the `act_` prefix for you
- **OR** use the `list_ad_accounts()` helper function to find all your accounts:

```python
from meta_ab_test_campaign import list_ad_accounts

accounts = list_ad_accounts(
    access_token="YOUR_TOKEN",
    app_id="YOUR_APP_ID", 
    app_secret="YOUR_APP_SECRET"
)
# This will print all your ad accounts with the correct format
```

**Facebook Page ID:**
- Go to your Facebook Page
- Click "About"
- Scroll to find "Page ID"

**Instagram Account ID:**
- Must be a Business or Creator Instagram account connected to your Facebook Page
- Go to Instagram Settings → Account → Switch to Professional Account
- Connect to your Facebook Page
- Get ID from Meta Business Settings → Instagram Accounts
- **If you don't have Instagram**: Simply pass `None` or don't include this parameter - ads will only run on Facebook

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Example

```python
from meta_ab_test_campaign import create_meta_ab_test_campaign

# Without Instagram (Facebook only)
result = create_meta_ab_test_campaign(
    access_token="YOUR_ACCESS_TOKEN",
    app_id="YOUR_APP_ID",
    app_secret="YOUR_APP_SECRET",
    ad_account_id="123456789",  # Will be converted to act_123456789 automatically
    brand="MyBrand",
    image_url_a="https://example.com/image_variant_a.jpg",
    image_url_b="https://example.com/image_variant_b.jpg",
    primary_text="Discover our amazing products today!",
    headline="Shop Now and Save",
    description="Limited time offer - don't miss out!",
    destination_url="https://www.yourbrand.com",
    facebook_page_id="123456789",
    instagram_account_id=None,  # None for Facebook-only campaigns
    lifetime_budget=10000,  # Budget in your account's currency
    age_min=24,
    age_max=34
)

print(f"Campaign created: {result['campaign_id']}")
```

### Finding Your Ad Account ID

If you're not sure what your Ad Account ID is:

```python
from meta_ab_test_campaign import list_ad_accounts

# This will print all your ad accounts
accounts = list_ad_accounts(
    access_token="YOUR_TOKEN",
    app_id="YOUR_APP_ID",
    app_secret="YOUR_APP_SECRET"
)
```

### Checking Campaign Performance

```python
from meta_ab_test_campaign import get_campaign_insights

insights = get_campaign_insights(
    access_token="YOUR_ACCESS_TOKEN",
    app_id="YOUR_APP_ID",
    app_secret="YOUR_APP_SECRET",
    adset_a_id=result['adset_a_id'],
    adset_b_id=result['adset_b_id']
)

print("Variant A Performance:", insights['variant_a'])
print("Variant B Performance:", insights['variant_b'])
```

## Function Parameters

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `access_token` | str | Meta Marketing API access token |
| `app_id` | str | Meta App ID |
| `app_secret` | str | Meta App Secret |
| `ad_account_id` | str | Ad Account ID (format: act_XXXXX) |
| `brand` | str | Brand name for campaign naming |
| `image_url_a` | str | URL of first image variant |
| `image_url_b` | str | URL of second image variant |
| `primary_text` | str | Ad body copy |
| `headline` | str | Ad headline |
| `description` | str | Ad description |
| `destination_url` | str | Landing page URL |
| `facebook_page_id` | str | Facebook Page ID |

### Optional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `instagram_account_id` | str | None | Instagram Account ID (None for Facebook-only) |
| `lifetime_budget` | int | 10000 | Total lifetime budget in your account's currency |
| `age_min` | int | 24 | Minimum target age |
| `age_max` | int | 34 | Maximum target age |
| `campaign_objective` | str | OUTCOME_TRAFFIC | Campaign objective |
| `optimization_goal` | str | LINK_CLICKS | Optimization goal (CTR) |

## Campaign Configuration

The script creates campaigns with these settings:

- **Budget**: Configurable lifetime budget (default: 10,000 in your account's currency)
  - Split 50/50 between variants
  - Works with any currency: TRY, USD, EUR, GBP, etc.
  - The script automatically detects your account's currency
- **Location**: Turkey
- **Gender**: All genders
- **Bid Strategy**: Lowest Cost
- **Duration**: 7 days
- **Call-to-Action**: Learn More
- **Status**: Paused (for review before activation)

### Currency Handling

The script automatically detects your ad account's currency and applies the budget accordingly:

- **TRY account**: `lifetime_budget=10000` = 10,000 Turkish Lira
- **USD account**: `lifetime_budget=1000` = $1,000 USD  
- **EUR account**: `lifetime_budget=900` = €900 EUR

When you run the script, it will display:
```
Ad Account: My Business Account
Currency: USD
Total Budget: 1,000.00 USD
Budget per variant: 500.00 USD
```

**Examples for different currencies:**
```python
# Turkish Lira account
lifetime_budget=10000  # 10,000 TRY

# US Dollar account  
lifetime_budget=1000  # $1,000 USD

# Euro account
lifetime_budget=900  # €900 EUR

# British Pound account
lifetime_budget=800  # £800 GBP
```

## Important Notes

1. **Campaign starts PAUSED** - Review the campaign in Meta Ads Manager before activating
2. **Budget is automatically converted to cents** - The script handles this conversion (e.g., 10000 becomes 1000000 cents)
3. **Currency is auto-detected** - The script reads your account currency and displays it in the output
4. **Image URLs must be publicly accessible** - The script downloads images from URLs
5. **Test ending** - Monitor the campaign and manually end/declare winner after 7 days

## Optimization Goals

For different optimization goals, modify the parameters:

**For Engagement Rate:**
```python
campaign_objective='OUTCOME_ENGAGEMENT',
optimization_goal='POST_ENGAGEMENT'
```

**For Click-Through Rate (default):**
```python
campaign_objective='OUTCOME_TRAFFIC',
optimization_goal='LINK_CLICKS'
```

## Monitoring Your A/B Test

After 7 days, use the `get_campaign_insights()` function to compare:

- **CTR (Click-Through Rate)**: `ctr` field
- **Impressions**: `impressions` field
- **Clicks**: `clicks` field
- **Spend**: `spend` field
- **Engagement**: Check `actions` array for engagement metrics

Declare the winner based on whichever metric you're optimizing for (CTR in this case).

## Troubleshooting

### Common Errors

**"Invalid OAuth access token"**
- Your token has expired - generate a new one
- Make sure token has required permissions

**"Unsupported post request"**
- Check your Ad Account ID format (must start with `act_`)
- Verify you have permission to create ads on this account

**"Image hash is invalid"**
- Image URL must be publicly accessible
- Image must be in supported format (JPG, PNG)
- Check image meets Meta's ad specs (min 600x600px recommended)

**"Page ID is invalid"**
- Verify the Facebook Page ID
- Ensure Page is connected to your Business Manager

## Image Specifications

For best results, your images should meet these specs:

- **Format**: JPG or PNG
- **Aspect Ratio**: 1:1 (square) or 1.91:1 (landscape)
- **Resolution**: Minimum 600x600px (1200x1200px recommended)
- **File Size**: Under 30MB
- **Text**: Keep text on image to minimum (20% rule is deprecated but still good practice)

## API Rate Limits

Meta has rate limits on API calls:
- Be mindful when creating multiple campaigns in quick succession
- Implement retry logic for production use
- Consider implementing exponential backoff

## Security Best Practices

1. **Never commit tokens to version control**
2. Use environment variables:
```python
import os
ACCESS_TOKEN = os.getenv('META_ACCESS_TOKEN')
```
3. Rotate tokens regularly
4. Use the minimum permissions needed

## Support & Resources

- [Meta Marketing API Documentation](https://developers.facebook.com/docs/marketing-apis)
- [Facebook Business SDK for Python](https://github.com/facebook/facebook-python-business-sdk)
- [Meta Ad Specs](https://www.facebook.com/business/ads-guide)

## License

This script is provided as-is for educational and commercial use.

## Changelog

### Version 1.0
- Initial release
- A/B test campaign creation
- Turkey targeting
- CTR optimization
- 7-day test duration
