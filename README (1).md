# Telegram Bot for Vercel Deployment

នេះជា Telegram bot ដែលអាចបង្កើតរូបភាពពីអត្ថបទ និងអាច deploy ទៅ Vercel។

## Files ត្រូវ Push ទៅ GitHub Repository

**Files ចាំបាច់ដែលត្រូវតែមាន:**

1. **`api/webhook.py`** - Main webhook handler សម្រាប់ Vercel serverless functions
2. **`requirements.txt`** - Python dependencies
3. **`vercel.json`** - Vercel configuration file
4. **`README.md`** - ឯកសារណែនាំ (នេះ)

**Optional files:**
- **`main.py`** - Original polling version (មិនចាំបាច់សម្រាប់ Vercel)
- **`pyproject.toml`** - Poetry config (មិនចាំបាច់សម្រាប់ Vercel)

## វិធីសាស្រ្ត Deploy ជាមួយ Vercel

### ជំហានទី ១: រៀបចំ GitHub Repository

```bash
# ចុះ files ទៅ GitHub
git add api/webhook.py requirements.txt vercel.json README.md
git commit -m "Add Vercel deployment files"
git push origin main
```

### ជំហានទី ២: Set up Vercel Account

1. ចូលទៅ [vercel.com](https://vercel.com)
2. Sign up/Login ដោយប្រើ GitHub account
3. Connect GitHub repository របស់អ្នក

### ជំហានទី ៣: Deploy Project

1. **Import Project:**
   - ចុច "New Project" នៅ Vercel dashboard
   - ជ្រើសរើស GitHub repository របស់អ្នក
   - Vercel នឹង auto-detect Python project

2. **Configure Environment Variables:**
   - ចូលទៅ Project Settings → Environment Variables
   - បន្ថែម environment variable:
     ```
     Name: YOUR_BOT_TOKEN
     Value: [Your Telegram Bot Token]
     ```

3. **Deploy:**
   - ចុច "Deploy" button
   - រង់ចាំ deployment រួចរាល់

### ជំហានទី ៤: Set Webhook URL

បន្ទាប់ពី deploy រួចរាល់ អ្នកនឹងទទួលបាន URL (ឧ. `https://your-project.vercel.app`)

**Set webhook ដោយប្រើ curl:**

```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://your-project.vercel.app/api/webhook"}'
```

**ឬ ប្រើ browser:**

ចូលទៅ URL នេះ នៅ browser:
```
https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=https://your-project.vercel.app/api/webhook
```

### ជំហានទី ៥: Test Bot

1. ចូលទៅ Telegram និងរក bot របស់អ្នក
2. ផ្ញើ `/start` ដើម្បីទេស្ត
3. ផ្ញើ text message ណាមួយ ដើម្បីទទួលបានរូបភាព

## Important Notes

⚠️ **Vercel មិនគាំទ្រ Docker ទេ** - វាប្រើ serverless functions

✅ **ចាំណុចសំខាន់:**
- Bot ប្រើ webhook architecture (មិនមែន polling)
- Environment variables ត្រូវតែ configure នៅ Vercel
- កាលណាមាន changes ថ្មី auto-deploy ពី GitHub

## Troubleshooting

**ប្រសិនបើ bot មិនធ្វើការ:**

1. Check Vercel logs នៅ dashboard
2. ពិនិត្យ environment variables
3. Test webhook endpoint: `https://your-project.vercel.app/api/webhook`
4. ពិនិត្យថា webhook URL បាន set ត្រឹមត្រូវ

**Check webhook status:**
```bash
curl "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getWebhookInfo"
```

## Auto-Deploy Setup

Vercel នឹង auto-deploy នៅពេលណាមាន push ថ្មីទៅ GitHub:

- **Main branch** → Production deployment
- **Other branches** → Preview deployment

លើកលែងតែ production, preview deployments មានសុវត្ថិភាពសម្រាប់ testing។