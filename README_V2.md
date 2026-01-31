# Meta Ads TRUE A/B Test Campaign Creator - Version 2

**UPDATED:** Now creates a proper Meta A/B test using a single ad set with multiple ad creatives.

## What Changed from V1 to V2?

### Version 1 (Old - Not a True A/B Test):
- ❌ Created 2 separate ad sets
- ❌ Each ad set ran independently  
- ❌ Same person could see both variants
- ❌ Budget split manually (5,000 each)
- ❌ Required manual comparison

### Version 2 (New - TRUE A/B Test): ✅
- ✅ Creates 1 ad set with 2 ads
- ✅ Meta automatically splits the audience
- ✅ Each person sees ONLY one variant
- ✅ Budget optimized automatically
- ✅ Statistical validity built-in

## How the True A/B Test Works

When you activate the campaign:

1. **Audience Split**: Meta divides your target audience into two equal groups
2. **Variant Assignment**: 
   - Group 1 sees only Image A
   - Group 2 sees only Image B
3. **No Overlap**: The same person will never see both variants
4. **Budget Optimization**: Meta can allocate more budget to the better performer
5. **Statistical Validity**: Results are statistically valid for comparison

## Files

- **`meta_ab_test_campaign_v2.py`** - NEW: True A/B test (use this!)
- **`meta_ab_test_campaign.py`** - OLD: Manual comparison (deprecated)
- **`run_campaign.py`** - Runner script (already updated to use V2)
- **`find_ad_accounts.py`** - Helper to find your ad account ID
- **`requirements.txt`** - Dependencies

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Update run_campaign.py
Fill in your actual values at the top of the file.

### 3. Run
```bash
python run_campaign.py
```

## What You'll See in Ads Manager

After creating the campaign, you'll see:

```
Campaign: 2026-01-30_YourBrand_AB_Test
  └─ Ad Set: 2026-01-30_YourBrand_AB_Test_AdSet
       ├─ Ad A (Image Variant A)
       └─ Ad B (Image Variant B)
```

**Key Difference**: Both ads are in the SAME ad set, not separate ad sets.

## Comparing Results After 7 Days

Use the `get_campaign_insights()` function:

```python
from meta_ab_test_campaign_v2 import get_campaign_insights

insights = get_campaign_insights(
    access_token="YOUR_TOKEN",
    app_id="YOUR_APP_ID",
    app_secret="YOUR_APP_SECRET",
    ad_a_id=result['ad_a_id'],
    ad_b_id=result['ad_b_id']
)
```

This will show:
- Impressions for each variant
- Clicks for each variant
- CTR (Click-Through Rate) for each
- Automatically declares the winner

## Why This Approach is Better

1. **No Audience Overlap**: Ensures clean test results
2. **Budget Efficiency**: Meta can optimize spend toward the winner
3. **Statistical Validity**: Proper audience split ensures reliable results
4. **Industry Standard**: This is how professional marketers run A/B tests
5. **Simpler Management**: One ad set instead of two

## Important Notes

- ✅ Campaign starts PAUSED for your review
- ✅ Lifetime budget (not daily)
- ✅ Works with any currency (auto-detected)
- ✅ Instagram is optional
- ✅ 7-day test duration
- ✅ Optimized for CTR (Click-Through Rate)

## Migration from V1

If you already ran V1:
1. Pause or delete the old campaign (with 2 ad sets)
2. Run the new script with `meta_ab_test_campaign_v2.py`
3. This will create a proper A/B test

## Support

For detailed documentation, see the original README.md.

For Meta's official A/B testing documentation:
https://www.facebook.com/business/help/1738164643098669
