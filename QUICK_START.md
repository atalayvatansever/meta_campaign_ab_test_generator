# Quick Start Guide - Meta A/B Test Campaign

## Step-by-Step Instructions

### Step 1: Install Dependencies

Open terminal in VS Code (Terminal → New Terminal) and run:

```bash
pip install -r requirements.txt
```

### Step 2: Get Your Meta API Credentials

1. Go to https://developers.facebook.com/
2. Select or create your app
3. Get your:
   - **App ID** (from app dashboard)
   - **App Secret** (from app settings)
   - **Access Token** (from Graph API Explorer with `ads_management` permission)

### Step 3: Find Your Ad Account ID (Optional but Recommended)

1. Open `find_ad_accounts.py`
2. Fill in your credentials:
   ```python
   ACCESS_TOKEN = "your_actual_token"
   APP_ID = "your_actual_app_id"
   APP_SECRET = "your_actual_app_secret"
   ```
3. Right-click on `find_ad_accounts.py` → **Run Python File in Terminal**
4. Copy the "ID (use this)" value from the output

### Step 4: Set Up Your Campaign

1. Open `run_campaign.py`
2. Fill in ALL the values at the top:

```python
# Meta API Credentials
ACCESS_TOKEN = "EAABsb..."  # Your actual token
APP_ID = "123456789012345"  # Your actual app ID
APP_SECRET = "abc123..."  # Your actual app secret

# Ad Account
AD_ACCOUNT_ID = "123456789"  # From step 3, or from Meta Business Settings

# Campaign Details
BRAND = "YourBrandName"
IMAGE_URL_A = "https://yoursite.com/image1.jpg"
IMAGE_URL_B = "https://yoursite.com/image2.jpg"

# Ad Copy
PRIMARY_TEXT = "Your ad text here"
HEADLINE = "Your headline"
DESCRIPTION = "Your description"
DESTINATION_URL = "https://yourwebsite.com"

# Facebook & Instagram
FACEBOOK_PAGE_ID = "987654321"  # Your Facebook Page ID
INSTAGRAM_ACCOUNT_ID = None  # None if no Instagram

# Budget
LIFETIME_BUDGET = 10000  # Your budget in account currency
AGE_MIN = 24
AGE_MAX = 34
```

### Step 5: Run the Campaign Script

1. Right-click on `run_campaign.py`
2. Select **"Run Python File in Terminal"**
3. Watch the output - it will show you:
   - Account currency
   - Budget split
   - Campaign creation progress
   - Final campaign IDs

### Step 6: Review and Activate

1. Go to https://business.facebook.com/adsmanager
2. Find your campaign (it will be named with today's date + your brand)
3. Review everything
4. Click the toggle to activate when ready

## Common Issues & Solutions

### "Invalid OAuth access token"
- Your token expired → Generate a new one
- Token doesn't have `ads_management` permission → Add it in Graph API Explorer

### "Image hash is invalid"
- Image URL isn't publicly accessible
- Try opening the URL in an incognito browser window
- Make sure it's a direct link to the image (ends in .jpg, .png)

### "Page ID is invalid"  
- Wrong Facebook Page ID
- Get it from your Facebook Page → About section

### "No ad accounts found"
- Your token doesn't have access to any ad accounts
- Make sure you're admin/advertiser on the ad account
- Check in Meta Business Settings that you have access

## What You'll See When It Runs

```
Starting campaign creation...
============================================================
Creating campaign: 2026-01-30_YourBrand
Ad Account: Your Business Account
Currency: USD
Total Budget: 10,000.00 USD
Budget per variant: 5,000.00 USD
------------------------------------------------------------
Uploading images...
✓ Image A uploaded: abc123...
✓ Image B uploaded: def456...
✓ Campaign created: 123456789
✓ Ad Set A created: 987654321
✓ Ad Set B created: 987654322
✓ Creative A created: 456789123
✓ Creative B created: 456789124
✓ Ad A created: 111222333
✓ Ad B created: 111222334

============================================================
A/B Test Campaign Created Successfully!
============================================================
Campaign Name: 2026-01-30_YourBrand
Campaign ID: 123456789
...
```

## Files Overview

- **`meta_ab_test_campaign.py`** - Main library (don't edit this)
- **`run_campaign.py`** - Fill in your values and run this ✓
- **`find_ad_accounts.py`** - Helper to find your ad account ID
- **`requirements.txt`** - Python dependencies
- **`README.md`** - Full documentation

## Need Help?

Check the full README.md for detailed troubleshooting and advanced options.
