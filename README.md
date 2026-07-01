# 👶 Shishu-Sneh — Enhanced Version

## New Features Added

### 🛡️ Admin Panel
- Login with `admin` / `admin123`
- View all users, children, growth records
- Vaccination compliance overview across all children
- Promote users to admin, create new admin accounts
- Platform-wide statistics dashboard

### 💉 Vaccination Checklist (Full India NIS Schedule)
- 34 vaccines mapped from birth to 5 years
- Auto-generated schedule based on child's DOB
- Mark vaccines as Done with one click
- Tabs: Overdue / Pending / Completed
- Progress bar showing % complete
- Add custom vaccine records
- Overdue vaccines highlighted in red

### 🌐 Multi-Language Support
- English / हिंदी (Hindi) / தமிழ் (Tamil)
- Language switcher in sidebar, persists across pages
- AI responses also adapt to selected language

### 📧 Email OTP Verification
- OTP required on signup before account creation
- 10-minute OTP expiry
- Demo mode shows OTP in UI (replace with SMTP for production)
- To enable real email: add SMTP config in `modules/email_otp.py`

### 🤖 Upgraded AI (Claude claude-sonnet-4-20250514)
- Was: local flan-t5-base (poor quality, large download)
- Now: Claude claude-sonnet-4-20250514 via Anthropic API
- Responds in selected language (Hindi/Tamil/English)
- Structured 4-section output with emojis
- Graceful fallback with rule-based suggestions if API unavailable

### 🎨 Improved UI
- Nunito font throughout
- Gradient hero header on dashboard
- Purple/pink brand palette
- Card-based feature grid
- Smooth hover animations
- Styled auth forms
- Dark sidebar with language selector

## Admin Credentials
- Username: `admin`
- Password: `admin123`

## Running the App
```bash
pip install streamlit
streamlit run app.py
```

## Production Notes
- Replace demo OTP in `modules/email_otp.py` with real SMTP/SendGrid
- Anthropic API key must be configured in environment or proxy
- Use hashed passwords in production (bcrypt/argon2)
