# Complete Walkthrough - Testing Azure DevOps Agent

Follow this guide to test the agent with a real Azure DevOps account in under 15 minutes!

---

## Part 1: Create Your Free Azure DevOps Account (5 minutes)

### Step 1: Go to Azure DevOps

Open your browser and go to: **https://dev.azure.com**

Click the big blue **"Start free"** button.

### Step 2: Sign In

You can sign in with:
- **Microsoft account** (Hotmail, Outlook.com, Xbox, etc.)
- **GitHub account**
- Or create a new Microsoft account

Choose whichever you have or create a new one.

### Step 3: Create Your Organization

After signing in, you'll be asked to create an organization:

1. **Continue** through the welcome screens
2. **Name your organization**: 
   - Choose something like "MyTestOrg2024" or use your name
   - This will be part of your URL: `https://dev.azure.com/MyTestOrg2024`
3. **Select location**: Choose the region closest to you
4. Click **Continue**

### Step 4: Create Your First Project

You'll now create a project:

1. **Project name**: Enter "TestProject" (or any name you like)
2. **Visibility**: Keep it **Private**
3. **Advanced** (optional): 
   - Work item process: Keep as **Agile**
   - Version control: Keep as **Git**
4. Click **Create project**

**🎉 Congratulations!** You now have a free Azure DevOps account!

You should see your project dashboard.

---

## Part 2: Add Sample Data (3 minutes)

Let's create some work items so we have data to test with.

### Create Work Items

1. On the left sidebar, click **"Boards"**
2. Click **"Work items"**
3. Click **"+ New Work Item"** (top left)
4. Select **"Task"** from the dropdown

5. **Create your first task:**
   - **Title**: "Setup development environment"
   - Click **"Save & Close"** (or just Save)

6. **Create more work items** (repeat steps 3-5):
   - "Write API documentation" (Task)
   - "Fix login bug" (Bug - if available)
   - "Add user profile feature" (User Story - if available)
   - "Test payment integration" (Task)

You should now have 4-5 work items in your project.

### Optional: Create a Repository

1. Click **"Repos"** on the left sidebar
2. Click **"Initialize"** to create a Git repository
3. You now have a code repository!

---

## Part 3: Create a Personal Access Token (3 minutes)

This is your "password" for the agent.

### Steps:

1. Click your **profile icon/picture** in the top-right corner
2. Click **"Personal access tokens"** (or "Security" → "Personal access tokens")
3. Click **"+ New Token"**

4. **Configure the token:**
   - **Name**: "DevOps Agent Test"
   - **Organization**: Select "All accessible organizations" OR your specific org
   - **Expiration (UTC)**: Choose "30 days" or "Custom defined"
   - **Scopes**: Click "Show all scopes" at the bottom
   
5. **Select these scopes** (scroll through and check these):
   - ✅ **Work Items** → **Read**
   - ✅ **Code** → **Read**
   - ✅ **Build** → **Read**
   - ✅ **Project and Team** → **Read** (optional)

6. Click **"Create"** at the bottom

7. **CRITICAL**: A popup will show your token
   - It looks like: `abcdefghijklmnopqrstuvwxyz0123456789ABCDEFG`
   - **COPY IT NOW** - click the copy icon
   - Paste it into a text file (Notepad, TextEdit, etc.)
   - **You cannot see it again!**

8. Click **"Close"**

---

## Part 4: Gather Your Credentials

You need three pieces of information. Let's find them:

### 1. Organization Name

Look at your browser's URL:
```
https://dev.azure.com/YOUR-ORG-NAME/TestProject
```

Your organization name is the part after `dev.azure.com/`

**Example**: If URL is `https://dev.azure.com/johndoe2024/TestProject`
Then your org is: `johndoe2024`

### 2. Project Name

This is the project you created. Usually "TestProject" or whatever you named it.

You can see it in the URL or at the top-left of the Azure DevOps page.

### 3. PAT Token

This is the long string you just copied (step 7 above).

**Write these down:**
```
Organization: ___________________
Project: ___________________
PAT Token: ___________________
```

---

## Part 5: Test the Connection (2 minutes)

Now let's verify everything works!

### Download and Run the Test Script

1. Make sure you have the `test_connection.py` file
2. Open your terminal/command prompt
3. Navigate to the folder with the files
4. Run:

```bash
python test_connection.py
```

or

```bash
python3 test_connection.py
```

### Enter Your Credentials

The script will ask you for:
1. Organization name (from Part 4)
2. Project name (from Part 4)
3. PAT Token (from Part 4)

### Expected Output

If everything works, you should see:

```
======================================================================
AZURE DEVOPS CONNECTION TEST
======================================================================

Test 1: Getting Project Information...
✅ SUCCESS! Connected to your project.
   Project Name: TestProject
   Project ID: abc-123-def-456
   Description: No description

Test 2: Getting Work Items...
✅ SUCCESS! Found 5 work items.

   Example work item:
   - ID: 1
   - Title: Setup development environment
   - Type: Task
   - State: New

Test 3: Getting Repositories...
✅ SUCCESS! Found 1 repositories.

   Repositories:
   - TestProject (ID: xyz-789)

======================================================================
🎉 ALL TESTS PASSED!
======================================================================

Your Azure DevOps connection is working correctly!
```

**If you see errors**, check:
- Did you copy the PAT token correctly? (no extra spaces)
- Is your organization name spelled correctly?
- Is your project name spelled correctly?
- Did you give the PAT the right permissions (Work Items: Read, Code: Read)?

---

## Part 6: Run the Full Agent (2 minutes)

Now that the connection works, let's use the full agent!

### Create the .env File

1. Find the file `.env.example` in your folder
2. Rename it to `.env` (remove the `.example`)
3. Open it in a text editor
4. Replace with your actual values:

```env
AZURE_DEVOPS_ORG=johndoe2024
AZURE_DEVOPS_PROJECT=TestProject
AZURE_DEVOPS_PAT=your-actual-token-here-abc123...
```

5. Save the file

### Run the Interactive Agent

In your terminal, run:

```bash
python interactive_agent.py
```

You should see:

```
============================================================
Azure DevOps Agent - Interactive Mode
============================================================
Ask me anything about your Azure DevOps project!

🤖 You: 
```

### Try These Queries

Type these one at a time:

1. **Show me recent work items**
   - You should see the 5 work items you created!

2. **Get work item 1**
   - Shows detailed info about work item #1

3. **List all repositories**
   - Shows your TestProject repository

4. **Show me all pipelines**
   - Might be empty if you haven't created pipelines yet

5. **exit**
   - Closes the agent

---

## Part 7: What's Next?

Now you have a working agent! Here's what you can do:

### Explore More Features

1. **Create more work items** in Azure DevOps
2. **Create pull requests** (need code in your repo first)
3. **Set up pipelines** for CI/CD
4. **Try code search** once you have code

### Customize the Agent

1. Modify `azure_devops_agent.py` to add new features
2. Create custom queries for your needs
3. Integrate it into your own scripts

### Use with Your Real Projects

Once you're comfortable, use the agent with your actual work projects:
1. Create a new PAT for your work account
2. Update the `.env` file with work credentials
3. Start querying your real projects!

---

## Troubleshooting Common Issues

### "Authentication failed" (401 error)

**Solution:**
- Your PAT token is wrong or expired
- Create a new token and make sure to copy it correctly
- Check that there are no extra spaces when you paste it

### "Project not found" (404 error)

**Solution:**
- Check the spelling of your organization and project names
- Make sure you're using the exact names (case-sensitive)
- Look at your Azure DevOps URL to verify the names

### "No work items found"

**Solution:**
- This is normal if you just created your project
- Go to Azure DevOps → Boards → Create some work items
- Try the query again

### "Module not found" errors

**Solution:**
```bash
pip install requests python-dotenv
```

### Can't run Python scripts

**Solution:**
- Make sure Python is installed: `python --version`
- Try `python3` instead of `python`
- On Windows, try `py` instead

---

## Quick Reference

### Your Credentials (fill this in):

```
Azure DevOps URL: https://dev.azure.com/___________
Organization: ___________
Project: ___________
PAT Token: ___________ (keep secret!)
```

### Useful Links:

- Your Azure DevOps: https://dev.azure.com
- Your Project: https://dev.azure.com/YOUR-ORG/YOUR-PROJECT
- Azure DevOps Docs: https://docs.microsoft.com/azure/devops

### Common Commands:

```bash
# Test connection
python test_connection.py

# Run interactive agent
python interactive_agent.py

# Run examples
python examples.py
```

---

## Summary Checklist

- [ ] Created free Azure DevOps account
- [ ] Created a project called "TestProject"
- [ ] Added 4-5 work items
- [ ] Created a Personal Access Token (PAT)
- [ ] Saved organization name, project name, and PAT
- [ ] Ran `test_connection.py` successfully
- [ ] Created `.env` file with credentials
- [ ] Ran `interactive_agent.py` successfully
- [ ] Queried work items successfully

**If you checked all boxes, you're done! 🎉**

---

## Need Help?

If you're stuck:
1. Re-read the troubleshooting section
2. Double-check your credentials
3. Make sure your PAT has the right permissions
4. Try creating a new PAT token

The most common issue is incorrect credentials - double-check those first!
