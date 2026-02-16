# 🚀 Azure DevOps AI Agent

A conversational command-line assistant that lets you manage Azure
DevOps projects using natural language instead of navigating the web UI.

Built with Python and Azure DevOps REST APIs.

------------------------------------------------------------------------

## 🎯 Overview

This tool connects to Azure DevOps using a Personal Access Token (PAT)
and allows you to:

-   View work items
-   Update work item status
-   Assign tasks
-   Modify priorities and descriptions
-   View repositories, builds, and pull requests

Instead of clicking through Azure DevOps:

    Change work item 2 status to Done

The agent handles the API call automatically.

------------------------------------------------------------------------

## 🧰 Tech Stack

-   Python 3
-   Azure DevOps REST API (v7.1)
-   requests
-   python-dotenv
-   JSON Patch for updates

------------------------------------------------------------------------

## 📂 Project Structure

    azuredevopsagent.py      # Core API logic
    interactive_agent.py     # CLI interface
    requirements.txt         # Dependencies
    .env                     # Credentials (not committed)

------------------------------------------------------------------------

## ⚙️ Setup

### 1️⃣ Clone Repository

    git clone https://github.com/yourusername/azure-devops-ai-agent.git
    cd azure-devops-ai-agent

### 2️⃣ Install Dependencies

    pip install -r requirements.txt

### 3️⃣ Create `.env` File

    AZUREDEVOPSORG=YourOrgName
    AZUREDEVOPSPROJECT=YourProjectName
    AZUREDEVOPSPAT=your-52-character-token

⚠️ Never commit your PAT token.

------------------------------------------------------------------------

## ▶️ Run the Agent

    python interactive_agent.py

------------------------------------------------------------------------

## 💬 Example Commands

    Show me recent work items
    What's the status of work item 3?
    Change work item 2 status to Doing
    Assign work item 5 to john@example.com

------------------------------------------------------------------------

## 🔐 Security

-   Uses environment variables
-   PAT token stored locally in `.env`
-   No hardcoded credentials

------------------------------------------------------------------------

## 📌 What This Project Demonstrates

-   REST API integration
-   Secure authentication handling
-   CLI application development
-   Cloud DevOps automation
-   Basic natural language parsing

------------------------------------------------------------------------

## 🚀 Future Enhancements

-   AI model integration
-   Web interface
-   Slack / Teams bot
-   Multi-project support
-   Automated reporting

------------------------------------------------------------------------

## 👤 Author

Built as a hands-on Azure DevOps automation project using Python and
REST APIs.
