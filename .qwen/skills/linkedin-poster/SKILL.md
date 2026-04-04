---
name: linkedin-poster
description: |
  Automatically post updates to LinkedIn for business promotion and lead generation.
  Uses Playwright browser automation to log in, compose posts, and publish content.
  Includes human-in-the-loop approval for all posts before publishing.
  
  ⚠️ WARNING: LinkedIn may detect and restrict automated access. Use responsibly
  and consider LinkedIn API for production use.
---

# LinkedIn Poster Skill

Automate LinkedIn posts for business promotion and lead generation.

## ⚠️ Important Notice

This skill uses LinkedIn Web automation. Be aware:
- **Terms of Service**: Automated posting may violate LinkedIn's ToS
- **Rate Limiting**: Don't post too frequently (maximum 3-5 posts per day)
- **Session Management**: Keep browser session persistent
- **Production Use**: Consider LinkedIn API instead

## Prerequisites

1. **Install Playwright**
   ```bash
   pip install playwright
   playwright install chromium
   ```

2. **LinkedIn Account**
   - Have LinkedIn credentials ready
   - Session will be saved for reuse

3. **Environment Variables**
   ```bash
   LINKEDIN_EMAIL=your@email.com
   LINKEDIN_PASSWORD=your_password
   ```

## Usage

### Post to LinkedIn

```bash
# Create a new post (requires approval)
python linkedin_poster.py --post "Excited to announce our new AI Employee service!"

# Post with image
python linkedin_poster.py --post "Check out our latest project!" --image /path/to/image.jpg

# Schedule post for later
python linkedin_poster.py --post "Morning update!" --schedule "2026-03-04 09:00"

# Check pending posts
python linkedin_poster.py --list-pending

# Approve and publish pending post
python linkedin_poster.py --approve 1
```

### Authentication Flow

First time setup:

```bash
# Login to LinkedIn
python linkedin_poster.py --login

# This will:
# 1. Open browser to LinkedIn
# 2. Enter credentials from environment
# 3. Save session for future use
```

## Configuration

### Environment Variables

Create `.env` file:

```bash
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password
LINKEDIN_SESSION_PATH=~/.linkedin_session
VAULT_PATH=/path/to/AI_Employee_Vault
MAX_POSTS_PER_DAY=3
```

### Post Templates

Create templates in `AI_Employee_Vault/Templates/linkedin_posts.md`:

```markdown
## Business Update Template

🚀 **Business Update**

We're excited to share [ACHIEVEMENT]!

Our team has been working hard to [DESCRIPTION].

#BusinessUpdate #Innovation #Growth

---

## Service Announcement Template

📢 **New Service Alert**

Introducing [SERVICE NAME]!

Helping businesses like yours [BENEFIT].

Contact us today to learn more!

#NewService #Business #AI
```

## Integration with AI Employee

```
AI_Employee_Vault/
├── Needs_Action/
│   └── LINKEDIN_POST_20260303_103000.md  ← Post request
├── Pending_Approval/
│   └── APPROVE_LINKEDIN_POST_...md       ← Awaiting approval
├── Approved/
│   └── APPROVE_LINKEDIN_POST_...md       ← Approved, ready to post
└── Done/
    └── LINKEDIN_POST_...md               ← Posted successfully
```

## Approval Workflow

### Step 1: Create Post Request

The AI Employee creates a post request file:

```markdown
---
type: linkedin_post
content: |
  🚀 Excited to announce our new AI Employee service!
  
  Automate your business tasks with our intelligent assistant.
  
  #AI #Automation #Business
scheduled_time: 2026-03-04T09:00:00
status: pending_approval
created: 2026-03-03T10:30:00
---

# LinkedIn Post Request

## Post Content

🚀 Excited to announce our new AI Employee service!

Automate your business tasks with our intelligent assistant.

#AI #Automation #Business

## To Approve

Move this file to `/Approved` folder.

## To Reject

Move this file to `/Rejected` folder with reason.
```

### Step 2: Human Review

Review the post content and move file to `/Approved` when ready.

### Step 3: Automatic Publishing

Orchestrator detects approved file and publishes to LinkedIn.

## Post Content Guidelines

### Best Practices

1. **Length**: Keep posts under 1,300 characters
2. **Hashtags**: Use 3-5 relevant hashtags
3. **Timing**: Post during business hours (9 AM - 5 PM)
4. **Engagement**: Respond to comments within 24 hours
5. **Variety**: Mix promotional, educational, and personal content

### Content Types

| Type | Purpose | Example |
|------|---------|---------|
| Business Update | Share milestones | "Reached 100 clients!" |
| Service Promo | Promote offerings | "New AI service launched" |
| Educational | Share knowledge | "5 tips for automation" |
| Behind Scenes | Humanize brand | "Team working hard" |
| Client Success | Social proof | "Client X achieved Y" |

## Security Considerations

1. **Credentials**: Never store in plain text
2. **Session Storage**: Session saved locally, protect the file
3. **Rate Limiting**: Maximum 3-5 posts per day
4. **Logout Option**: Can clear session with `--logout` flag

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login fails | Check credentials, 2FA may be enabled |
| Post doesn't publish | Check network, LinkedIn may be blocking automation |
| Session expired | Run `--login` again |
| "Too many requests" | LinkedIn rate limiting - wait 24 hours |

## Example Output

```
2026-03-03 10:30:00 - LinkedInPoster - INFO - Starting post creation
2026-03-03 10:30:05 - LinkedInPoster - INFO - Loading session...
2026-03-03 10:30:10 - LinkedInPoster - INFO - Navigating to LinkedIn
2026-03-03 10:30:15 - LinkedInPoster - INFO - Creating post...
2026-03-03 10:30:25 - LinkedInPoster - INFO - Post published successfully!
2026-03-03 10:30:26 - LinkedInPoster - INFO - Post URL: https://linkedin.com/posts/...
```

## Alternative: LinkedIn API

For production use, consider official API:

- [LinkedIn Marketing Developer Platform](https://developer.linkedin.com/)
- Official, ToS-compliant
- Requires app approval
- Supports posting, analytics, and more

---

*Part of AI Employee Silver Tier - LinkedIn Automation*
