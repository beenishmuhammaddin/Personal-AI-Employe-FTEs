---
name: human-in-the-loop-approval
description: |
  Human-in-the-Loop (HITL) approval workflow for sensitive AI actions.
  File-based approval system where AI creates approval requests in
  /Pending_Approval and humans move them to /Approved for execution.
---

# Human-in-the-Loop (HITL) Approval Workflow

Safe, file-based approval system for AI Employee actions.

## Overview

The HITL workflow ensures human oversight for sensitive operations:

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  AI Detects     │────▶│  Creates Approval │────▶│  Human Reviews  │
│  Action Needed  │     │  Request File     │     │  & Decides      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                                        │
                          ┌─────────────────────────────┼─────────────┐
                          ▼                             ▼             ▼
                   ┌──────────────┐            ┌──────────────┐ ┌──────────┐
                   │ Move to      │            │ Move to      │ │ Keep in  │
                   │ /Approved    │            │ /Rejected    │ │ Pending  │
                   └──────────────┘            └──────────────┘ └──────────┘
                          │                             │
                          ▼                             ▼
                   ┌─────────────────┐          ┌─────────────────┐
                   │ Execute Action  │          │ Log & Archive   │
                   │ Log Success     │          │ Notify AI       │
                   └─────────────────┘          └─────────────────┘
```

## Folder Structure

```
AI_Employee_Vault/
├── Pending_Approval/     ← AI creates approval requests here
│   ├── APPROVE_PAYMENT_Client_A_20260303.md
│   ├── APPROVE_EMAIL_Invoice_20260303.md
│   └── APPROVE_POST_LinkedIn_20260303.md
├── Approved/             ← Human moves files here to approve
│   └── (processed by orchestrator)
├── Rejected/             ← Human moves files here to reject
│   └── (logged and archived)
└── Done/                 ← Completed actions archived here
```

## Approval Categories

### Always Require Approval

| Action Type | Threshold | Reason |
|-------------|-----------|--------|
| Payments | > $200 or new payee | Financial risk |
| Email Send | New contacts, bulk (>10) | Reputation risk |
| Social Posts | All posts | Brand representation |
| File Delete | Any deletion | Data loss prevention |
| Contract Changes | Any modification | Legal implications |

### Auto-Approved Actions

| Action Type | Conditions |
|-------------|------------|
| Categorization | Transaction categorization |
| Draft Creation | Creating drafts (not sending) |
| Data Entry | Logging to Accounting |
| File Move | Moving to /Done folder |

## Approval Request Format

### Payment Approval

```markdown
---
type: approval_request
action: payment
amount: 500.00
currency: USD
recipient: Client A
recipient_account: Bank XXXX1234
reason: Invoice #1234 payment
created: 2026-03-03T10:30:00Z
expires: 2026-03-04T10:30:00Z
status: pending
priority: normal
---

# Payment Approval Request

## Payment Details

- **Amount:** $500.00 USD
- **Recipient:** Client A
- **Account:** Bank XXXX1234
- **Reference:** Invoice #1234
- **Due Date:** March 15, 2026

## Justification

Payment for consulting services rendered in February 2026.
Invoice verified against contract terms.

## To Approve

1. Review the payment details above
2. Move this file to `/Approved` folder

## To Reject

1. Add rejection reason below
2. Move this file to `/Rejected` folder

## Rejection Reason (if applicable)

*Add reason here if rejecting*

---

*Created by AI Employee - Requires human approval*
```

### Email Send Approval

```markdown
---
type: approval_request
action: email_send
to: client@example.com
subject: Invoice #INV-2026-001
has_attachment: true
created: 2026-03-03T10:30:00Z
status: pending
---

# Email Send Approval Request

## Email Details

- **To:** client@example.com
- **Subject:** Invoice #INV-2026-001
- **Attachment:** INV-2026-001.pdf

## Email Content

Dear Client,

Please find attached your invoice for services rendered.

Amount: $2,500.00
Due Date: March 18, 2026

Best regards,
AI Employee

## To Approve

Move this file to `/Approved` folder

## To Reject

Move this file to `/Rejected` folder with reason

---

*Created by AI Employee - Requires human approval*
```

## Human Workflow

### Step 1: Review Pending Approvals

Check `Pending_Approval/` folder regularly:

```bash
# List pending approvals
ls AI_Employee_Vault/Pending_Approval/

# Or view in Obsidian
# Navigate to Pending_Approval folder
```

### Step 2: Review Details

Open each approval request file and review:
- Action type and details
- Amount/value involved
- Justification provided
- Any deadlines

### Step 3: Make Decision

**Approve:**
```bash
# Move to Approved folder
mv Pending_Approval/APPROVE_*.md Approved/
```

**Reject:**
```bash
# Add rejection reason to file
echo "## Rejection Reason\n\nNot budgeted for this quarter." >> file.md

# Move to Rejected folder
mv Pending_Approval/APPROVE_*.md Rejected/
```

### Step 4: Orchestrator Executes

The orchestrator monitors `/Approved` folder:

```python
# In orchestrator.py
approved_files = list(approved_folder.glob('*.md'))
for file in approved_files:
    execute_approved_action(file)
    move_to_done(file)
```

## Integration with AI Employee

### Creating Approval Request (in AI Code)

```python
def create_payment_approval(payment_details):
    """Create approval request for payment."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'APPROVE_PAYMENT_{payment_details["recipient"]}_{timestamp}.md'
    filepath = pending_approval / filename
    
    content = f'''---
type: approval_request
action: payment
amount: {payment_details["amount"]}
recipient: {payment_details["recipient"]}
reason: {payment_details["reason"]}
created: {datetime.now().isoformat()}
status: pending
---

# Payment Approval Request

## Payment Details

- **Amount:** ${payment_details["amount"]}
- **Recipient:** {payment_details["recipient"]}
- **Reason:** {payment_details["reason"]}

## To Approve

Move this file to `/Approved` folder

## To Reject

Move this file to `/Rejected` folder

---

*Created by AI Employee*
'''
    
    filepath.write_text(content)
    logger.info(f'Created approval request: {filename}')
    return filepath
```

### Processing Approved Actions

```python
def process_approved_action(filepath: Path):
    """Process an approved action file."""
    content = filepath.read_text()
    
    # Parse frontmatter
    metadata = parse_frontmatter(content)
    
    action_type = metadata.get('action')
    
    if action_type == 'payment':
        execute_payment(metadata)
    elif action_type == 'email_send':
        send_email(metadata)
    elif action_type == 'linkedin_post':
        post_to_linkedin(metadata)
    else:
        logger.warning(f'Unknown action type: {action_type}')
        return False
    
    # Move to Done
    done_path = done_folder / filepath.name
    filepath.rename(done_path)
    logger.info(f'Action completed: {filepath.name}')
    
    return True
```

## Security Features

### Expiration

Approval requests can have expiration:

```yaml
expires: 2026-03-04T10:30:00Z
```

Orchestrator checks expiration:

```python
if metadata.get('expires'):
    expiry = parse_datetime(metadata['expires'])
    if datetime.now() > expiry:
        logger.warning(f'Approval expired: {filepath.name}')
        move_to_rejected(filepath)
        return
```

### Audit Logging

All approvals logged:

```json
{
  "timestamp": "2026-03-03T10:30:00Z",
  "action_type": "payment",
  "amount": 500.00,
  "recipient": "Client A",
  "approval_status": "approved",
  "approved_by": "human",
  "approved_at": "2026-03-03T11:00:00Z",
  "executed_at": "2026-03-03T11:00:05Z",
  "result": "success"
}
```

## Best Practices

1. **Review Daily**: Check pending approvals at least once daily
2. **Set Deadlines**: Add expiration to time-sensitive actions
3. **Document Rejections**: Always add reason when rejecting
4. **Audit Weekly**: Review approval logs weekly
5. **Update Thresholds**: Adjust approval thresholds as needed

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Approval not processed | Check orchestrator is running |
| File stays in Approved | Check orchestrator logs for errors |
| Multiple approvals created | Deduplicate by action hash |
| Expired approvals | Set up daily cleanup job |

---

*Part of AI Employee Silver Tier - Human-in-the-Loop Safety*
