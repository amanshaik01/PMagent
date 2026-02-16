╔════════════════════════════════════════════════════════════════════╗
║          AZURE DEVOPS AGENT - QUICK START GUIDE                    ║
╚════════════════════════════════════════════════════════════════════╝

📋 SETUP CHECKLIST (15 minutes total)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

□ STEP 1: Create Free Account (5 min)
  → Go to: https://dev.azure.com
  → Click "Start free"
  → Sign in with Microsoft/GitHub account
  → Create organization (e.g., "MyTestOrg2024")
  → Create project (e.g., "TestProject")

□ STEP 2: Add Sample Data (3 min)
  → Click "Boards" → "Work items"
  → Click "+ New Work Item" → "Task"
  → Create 4-5 work items with different titles
  → (Optional) Initialize a Git repository

□ STEP 3: Create Access Token (3 min)
  → Click profile icon → "Personal access tokens"
  → Click "+ New Token"
  → Name: "DevOps Agent Test"
  → Expiration: 30 days
  → Scopes: ✓ Work Items (Read)
            ✓ Code (Read)
            ✓ Build (Read)
  → Click "Create"
  → COPY THE TOKEN IMMEDIATELY! (You won't see it again)

□ STEP 4: Save Your Credentials
  Organization: ___________________ (from URL)
  Project: ___________________
  PAT Token: ___________________ (paste from clipboard)

□ STEP 5: Test Connection (2 min)
  → Run: python test_connection.py
  → Enter your credentials when prompted
  → Should see "ALL TESTS PASSED! 🎉"

□ STEP 6: Configure Agent (1 min)
  → Rename .env.example to .env
  → Edit .env with your credentials
  → Save file

□ STEP 7: Run the Agent! (1 min)
  → Run: python interactive_agent.py
  → Try: "Show me recent work items"
  → You should see your work items!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 EXAMPLE QUERIES TO TRY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

"Show me recent work items"     → Lists last 10 work items
"Get work item 1"                → Shows details of work item #1
"List all repositories"          → Shows all repos in project
"Show active pull requests"      → Lists open PRs
"Show me recent builds"          → Shows build history
"Search for 'login' in code"     → Searches code files
"exit"                           → Quit the agent

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  COMMON ISSUES & FIXES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❌ "Authentication failed"
   ✓ Check PAT token is copied correctly (no spaces)
   ✓ Create a new token if expired
   ✓ Verify token has correct scopes

❌ "Project not found"
   ✓ Check organization and project names
   ✓ Look at URL: dev.azure.com/ORG/PROJECT
   ✓ Names are case-sensitive

❌ "No work items found"
   ✓ Create work items in Azure DevOps first
   ✓ Go to Boards → Work items → Create

❌ "Module not found"
   ✓ Run: pip install requests python-dotenv

❌ "Python not found"
   ✓ Try: python3 instead of python
   ✓ Or install Python from python.org

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📁 FILES YOU NEED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ test_connection.py       → Test if credentials work
✓ interactive_agent.py     → Main interactive agent
✓ azure_devops_agent.py    → Core agent code
✓ .env.example             → Template for credentials
✓ requirements.txt         → Dependencies to install
✓ COMPLETE_WALKTHROUGH.md  → Full detailed guide

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔒 SECURITY REMINDERS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️  NEVER share your PAT token
⚠️  Don't commit .env file to Git
⚠️  Set token expiration (30-90 days)
⚠️  Use minimal permissions (Read only)
⚠️  Create new tokens regularly

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 NEXT STEPS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Explore your Azure DevOps project
2. Create more work items, repos, pipelines
3. Try different queries with the agent
4. Customize the agent for your needs
5. Use with your real work projects!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Need detailed instructions? Read: COMPLETE_WALKTHROUGH.md

Good luck! 🎉
