# Gmail Email Cleaner

Automatically mark all unread emails as read and delete all drafts in your Gmail account using the Gmail API.

## What This Tool Does

- ✅ **Mark all unread emails as read** - Clears your unread count without opening individual emails
- 🗑️ **Delete all draft emails** - Removes all saved drafts from your account
- 🔒 **Secure OAuth2 authentication** - Uses official Google authentication (no passwords stored)
- 📊 **Handles large inboxes** - Processes emails in batches with pagination support
- 📈 **Progress tracking** - Real-time feedback on what's being processed

**Important**: This tool does NOT read email content - it only modifies read status and deletes drafts.

## Prerequisites

- Python 3.6 or higher
- A Google account with Gmail
- Internet connection

## Setup Instructions

### Step 1: Install Python Dependencies
```bash
pip3 install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
```

### Step 2: Set Up Google Cloud Project & Gmail API

#### 2.1: Create a Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click the project dropdown at the top → **"New Project"**
3. Enter project name (e.g., "Gmail Cleaner") → **Create**
4. Wait for the project to be created, then select it from the dropdown

#### 2.2: Enable Gmail API
1. In the search bar, type **"Gmail API"** → press Enter
2. Click on **"Gmail API"** from the results
3. Click the **"ENABLE"** button
4. Wait for it to enable (takes a few seconds)

#### 2.3: Configure OAuth Consent Screen
1. Go to **"APIs & Services"** → **"OAuth consent screen"** (left sidebar)
2. Choose **"External"** user type → **Create**
3. Fill in the required fields:
   - **App name**: Gmail Cleaner
   - **User support email**: Your email address
   - **Developer contact**: Your email address
4. Click **"SAVE AND CONTINUE"**
5. On **"Scopes"** page → **"SAVE AND CONTINUE"** (no changes needed)
6. On **"Test users"** page:
   - Click **"+ ADD USERS"**
   - Enter your Gmail address (the account you want to clean)
   - Click **"ADD"** → **"SAVE AND CONTINUE"**

#### 2.4: Create OAuth2 Credentials
1. Go to **"APIs & Services"** → **"Credentials"** (left sidebar)
2. Click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
3. Select **"Application type"**: **Desktop app**
4. Enter **"Name"**: Gmail Cleaner Desktop
5. Click **"CREATE"**

#### 2.5: Download Credentials File
1. A popup shows your client ID and secret → Click **"DOWNLOAD JSON"**
2. The downloaded file has a long name like:
   ```
   client_secret_1234567890-abc...googleusercontent.com.json
   ```
3. **IMPORTANT**: Rename it to exactly `credentials.json`
4. Move `credentials.json` to the same folder as `gmail_email_cleaner.py`

### Step 3: Run the Script

```bash
python3 gmail_email_cleaner.py
```

#### First Run (One-time authentication):
1. The script opens your browser automatically
2. Select your Google account
3. You may see a warning "Google hasn't verified this app" → Click **"Continue"**
4. Review permissions → Click **"Allow"**
5. Browser shows "The authentication flow has completed" → Close the browser
6. Return to terminal → Script continues and processes emails

#### Subsequent Runs:
- No browser needed - authentication is saved in `token.pickle`
- Simply run: `python3 gmail_email_cleaner.py`

## How It Works

1. **Authentication**: Uses OAuth2 to securely access your Gmail (no passwords stored)
2. **Pagination**: Fetches emails in batches of 500 to handle large inboxes
3. **Mark as Read**: Removes the "UNREAD" label from all unread emails
4. **Delete Drafts**: Permanently deletes all draft emails
5. **Progress Updates**: Shows real-time progress for each operation

## Project Structure

```
Email_Helper/
├── gmail_email_cleaner.py    # Main Python script
├── credentials.json          # OAuth credentials (you create this)
├── token.pickle              # Saved auth token (auto-generated)
├── .gitignore                # Prevents committing sensitive files
└── README.md                 # This documentation
```

**Note**: `credentials.json` and `token.pickle` are automatically excluded from git via `.gitignore` to protect your credentials.

## Example Output

```
🚀 Starting Gmail inbox cleanup...
✅ Successfully connected to Gmail: your-email@gmail.com

📧 Processing unread emails...
🔍 Searching for unread emails...
   📄 Processing page 1...
   ✅ Found 500 unread emails on page 1
   📄 Processing page 2...
   ✅ Found 347 unread emails on page 2
📧 TOTAL unread emails found: 847 across 2 pages
✅ Marked email as read: 18f3a2b1c9d4e5f6...
✅ Marked email as read: 29g4b3c2d0e6f7g8...
[... continues for all emails ...]
📊 Successfully marked 847 out of 847 emails as read

📝 Processing draft emails...
🔍 Searching for draft emails...
   📄 Processing drafts page 1...
   ✅ Found 12 drafts on page 1
📝 TOTAL draft emails found: 12 across 1 pages
🗑️  Deleted draft: 3a5c7d9e2f4g6h8i...
🗑️  Deleted draft: 4b6d8e0f3g5h7i9j...
[... continues for all drafts ...]
📊 Successfully deleted 12 out of 12 draft emails

✅ Cleanup complete!
📊 Summary:
   - Emails marked as read: 847
   - Draft emails deleted: 12
```

## Troubleshooting

### `credentials.json not found!`
- Download the JSON file from Google Cloud Console (see Step 2.5)
- Rename it from `client_secret_...json` to exactly `credentials.json`
- Place it in the same folder as the Python script

### `Gmail API has not been enabled`
- Return to [Google Cloud Console](https://console.cloud.google.com/)
- Ensure your project is selected (top dropdown)
- Search for "Gmail API" → verify it shows "MANAGE" (meaning it's enabled)
- If it shows "ENABLE", click it and wait for activation

### `Access blocked: This app's request is invalid`
- Make sure you added your Gmail address as a test user (Step 2.3)
- Wait 5-10 minutes for changes to propagate
- Delete `token.pickle` and try again

### `Google hasn't verified this app` warning
- This is normal for personal projects
- Click **"Advanced"** → **"Go to Gmail Cleaner (unsafe)"**
- You can trust this because YOU created the app

### `Invalid scope` or permission errors
- Delete `token.pickle` file: `rm token.pickle`
- Run the script again to re-authenticate with fresh permissions

### Script runs but nothing happens
- Check if you actually have unread emails or drafts
- Verify the Gmail account matches the one you authenticated with

## Security & Privacy

- ✅ **Official Gmail API**: Uses Google's official API, not third-party services
- ✅ **OAuth2 Authentication**: No passwords stored anywhere
- ✅ **Local Credentials**: All credentials stay on your computer
- ✅ **Minimal Permissions**: Only requests `gmail.modify` scope (read/modify emails)
- ✅ **No Data Collection**: Script doesn't send data anywhere except to Google's servers
- 🔒 **Keep credentials.json private**: Never share or commit to git (protected by `.gitignore`)

## Permissions Explained

The script requests the `gmail.modify` scope which allows it to:
- ✅ Read email metadata (IDs, labels, dates)
- ✅ Modify email labels (mark as read/unread)
- ✅ Delete drafts
- ❌ Cannot send emails
- ❌ Cannot read email content
- ❌ Cannot permanently delete inbox emails

## Uninstalling

To remove all traces:
1. Delete the project folder
2. Go to [Google Cloud Console](https://console.cloud.google.com/) → Delete the project
3. Go to [Google Account Permissions](https://myaccount.google.com/permissions) → Revoke access to "Gmail Cleaner"

---

**Questions or issues?** Check the troubleshooting section above or review your Google Cloud Console setup.