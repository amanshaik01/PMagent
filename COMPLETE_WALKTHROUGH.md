"""
Azure DevOps Agent
An agent that accesses Azure DevOps information and returns results based on queries.
"""

import requests
import base64
import json
from typing import Optional, Dict, List, Any
from dataclasses import dataclass


@dataclass
class AzureDevOpsConfig:
    """Configuration for Azure DevOps connection"""
    organization: str
    project: str
    personal_access_token: str
    api_version: str = "7.1"
    
    @property
    def base_url(self) -> str:
        return f"https://dev.azure.com/{self.organization}/{self.project}"
    
    @property
    def headers(self) -> Dict[str, str]:
        """Generate authentication headers"""
        auth_string = f":{self.personal_access_token}"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()
        return {
            "Authorization": f"Basic {encoded_auth}",
            "Content-Type": "application/json"
        }


class AzureDevOpsAgent:
    """Agent for interacting with Azure DevOps"""
    
    def __init__(self, config: AzureDevOpsConfig):
        self.config = config
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make a request to Azure DevOps API"""
        url = f"{self.config.base_url}/{endpoint}"
        params = params or {}
        params["api-version"] = self.config.api_version
        
        try:
            response = requests.get(url, headers=self.config.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def get_work_items(self, query: Optional[str] = None, top: int = 10) -> Dict[str, Any]:
        """
        Get work items from Azure DevOps
        
        Args:
            query: WIQL query string (optional)
            top: Number of items to return
        """
        if query:
            # Use WIQL query
            wiql_url = f"https://dev.azure.com/{self.config.organization}/{self.config.project}/_apis/wit/wiql"
            payload = {"query": query}
            
            try:
                response = requests.post(
                    wiql_url,
                    headers=self.config.headers,
                    params={"api-version": self.config.api_version},
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                
                # Get full work item details
                if "workItems" in result and result["workItems"]:
                    ids = [str(wi["id"]) for wi in result["workItems"][:top]]
                    return self.get_work_items_by_ids(ids)
                return result
            except requests.exceptions.RequestException as e:
                return {"error": str(e)}
        else:
            # Get recent work items
            query = f"SELECT [System.Id], [System.Title], [System.State] FROM WorkItems WHERE [System.TeamProject] = '{self.config.project}' ORDER BY [System.ChangedDate] DESC"
            return self.get_work_items(query, top)
    
    def get_work_items_by_ids(self, ids: List[str]) -> Dict[str, Any]:
        """Get work items by their IDs"""
        ids_param = ",".join(ids)
        endpoint = f"_apis/wit/workitems?ids={ids_param}&$expand=all"
        return self._make_request(endpoint)
    
    def get_work_item_by_id(self, work_item_id: int) -> Dict[str, Any]:
        """Get a specific work item by ID"""
        endpoint = f"_apis/wit/workitems/{work_item_id}"
        return self._make_request(endpoint)
    
    def update_work_item(self, work_item_id: int, updates: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a work item
        
        Args:
            work_item_id: ID of the work item to update
            updates: Dictionary of field updates. Example:
                {
                    "System.State": "Active",
                    "System.AssignedTo": "user@example.com",
                    "Microsoft.VSTS.Common.Priority": 1,
                    "System.Title": "New title",
                    "System.Description": "New description"
                }
        
        Returns:
            Updated work item data
        """
        url = f"https://dev.azure.com/{self.config.organization}/{self.config.project}/_apis/wit/workitems/{work_item_id}"
        
        # Build the JSON Patch document
        patch_document = []
        for field, value in updates.items():
            patch_document.append({
                "op": "add",
                "path": f"/fields/{field}",
                "value": value
            })
        
        headers = self.config.headers.copy()
        headers["Content-Type"] = "application/json-patch+json"
        
        try:
            response = requests.patch(
                url,
                headers=headers,
                params={"api-version": self.config.api_version},
                json=patch_document
            )
            
            # Better error handling
            if response.status_code != 200:
                error_detail = response.text
                try:
                    error_json = response.json()
                    error_message = error_json.get('message', error_detail)
                except:
                    error_message = error_detail
                
                return {
                    "error": f"HTTP {response.status_code}: {error_message}",
                    "status_code": response.status_code
                }
            
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def change_work_item_status(self, work_item_id: int, new_status: str) -> Dict[str, Any]:
        """
        Change the status/state of a work item
        
        Args:
            work_item_id: ID of the work item
            new_status: New status (e.g., "To Do", "Doing", "Done")
        """
        # First get the work item to check its type and current state
        work_item = self.get_work_item_by_id(work_item_id)
        if "error" in work_item:
            return work_item
        
        fields = work_item.get("fields", {})
        work_item_type = fields.get("System.WorkItemType", "Unknown")
        current_state = fields.get("System.State", "Unknown")
        
        # Try the status as-is first (user might know the exact name)
        result = self.update_work_item(work_item_id, {"System.State": new_status})
        
        # Add current state to result for debugging
        if "fields" in result:
            result["_previous_state"] = current_state
        
        return result
    
    def assign_work_item(self, work_item_id: int, assignee_email: str) -> Dict[str, Any]:
        """
        Assign a work item to someone
        
        Args:
            work_item_id: ID of the work item
            assignee_email: Email of the person to assign to
        """
        return self.update_work_item(work_item_id, {"System.AssignedTo": assignee_email})
    
    def update_work_item_priority(self, work_item_id: int, priority: int) -> Dict[str, Any]:
        """
        Update work item priority
        
        Args:
            work_item_id: ID of the work item
            priority: Priority level (1=High, 2=Medium, 3=Low, 4=Very Low)
        """
        return self.update_work_item(work_item_id, {"Microsoft.VSTS.Common.Priority": priority})
    
    def update_work_item_title(self, work_item_id: int, new_title: str) -> Dict[str, Any]:
        """
        Update work item title
        
        Args:
            work_item_id: ID of the work item
            new_title: New title for the work item
        """
        return self.update_work_item(work_item_id, {"System.Title": new_title})
    
    def update_work_item_description(self, work_item_id: int, new_description: str) -> Dict[str, Any]:
        """
        Update work item description
        
        Args:
            work_item_id: ID of the work item
            new_description: New description
        """
        return self.update_work_item(work_item_id, {"System.Description": new_description})
    
    def get_repositories(self) -> Dict[str, Any]:
        """Get all repositories in the project"""
        endpoint = "_apis/git/repositories"
        return self._make_request(endpoint)
    
    def get_pull_requests(self, repository_id: Optional[str] = None, status: str = "active") -> Dict[str, Any]:
        """
        Get pull requests
        
        Args:
            repository_id: Specific repository ID (optional)
            status: PR status (active, completed, abandoned, all)
        """
        if repository_id:
            endpoint = f"_apis/git/repositories/{repository_id}/pullrequests"
        else:
            endpoint = "_apis/git/pullrequests"
        
        params = {"searchCriteria.status": status}
        return self._make_request(endpoint, params)
    
    def get_pipelines(self) -> Dict[str, Any]:
        """Get all pipelines in the project"""
        endpoint = "_apis/pipelines"
        return self._make_request(endpoint)
    
    def get_pipeline_runs(self, pipeline_id: int, top: int = 10) -> Dict[str, Any]:
        """Get recent runs for a specific pipeline"""
        endpoint = f"_apis/pipelines/{pipeline_id}/runs"
        params = {"$top": top}
        return self._make_request(endpoint, params)
    
    def get_builds(self, top: int = 10) -> Dict[str, Any]:
        """Get recent builds"""
        endpoint = "_apis/build/builds"
        params = {"$top": top}
        return self._make_request(endpoint, params)
    
    def search_code(self, search_text: str, top: int = 10) -> Dict[str, Any]:
        """Search for code in repositories"""
        url = f"https://almsearch.dev.azure.com/{self.config.organization}/{self.config.project}/_apis/search/codesearchresults"
        
        payload = {
            "searchText": search_text,
            "$top": top,
            "$skip": 0
        }
        
        try:
            response = requests.post(
                url,
                headers=self.config.headers,
                params={"api-version": self.config.api_version},
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
    
    def query(self, user_request: str) -> str:
        """
        Process a natural language request and return relevant information
        
        Args:
            user_request: Natural language query from the user
        """
        user_request_lower = user_request.lower()
        
        # Extract work item ID if present
        work_item_id = None
        import re
        id_match = re.search(r'\b(\d+)\b', user_request)
        if id_match:
            work_item_id = int(id_match.group(1))
        
        # Handle EDIT/UPDATE commands
        if any(keyword in user_request_lower for keyword in ["change", "update", "edit", "set", "assign", "move"]):
            if not work_item_id:
                return "❌ Please specify which work item to update (e.g., 'change work item 2 status to active')"
            
            # Change status/state
            if "status" in user_request_lower or "state" in user_request_lower:
                # Extract new status - look for it after "to"
                if " to " in user_request_lower:
                    status_part = user_request_lower.split(" to ")[-1].strip()
                    # Take the first word or two after "to"
                    status_words = status_part.split()[:2]
                    new_status = " ".join(status_words).title()  # Capitalize properly
                else:
                    return f"❌ Please use format: 'change work item {work_item_id} status to [status]'\nExample: 'change work item {work_item_id} status to Done'"
                
                result = self.change_work_item_status(work_item_id, new_status)
                
                if "error" in result:
                    error_msg = result.get("error", "Unknown error")
                    return f"❌ Failed to update work item #{work_item_id}\n   Error: {error_msg}"
                
                title = result.get("fields", {}).get("System.Title", "Unknown")
                actual_state = result.get("fields", {}).get("System.State", "Unknown")
                previous_state = result.get("_previous_state", "Unknown")
                
                if actual_state == previous_state:
                    return f"⚠️  Work item #{work_item_id}: '{title}'\n   Status unchanged: {actual_state}\n   You tried to set: {new_status}\n\n💡 This might mean:\n   - The state name is incorrect\n   - State transitions are restricted\n   - Run 'py check_states.py' to see valid states"
                
                return f"✅ Updated work item #{work_item_id}: '{title}'\n   Previous: {previous_state}\n   New Status: {actual_state}"
            
            # Assign work item
            elif "assign" in user_request_lower:
                # Try to extract email
                email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', user_request)
                
                if not email_match:
                    return f"❌ Please provide an email address\nExample: 'assign work item {work_item_id} to user@example.com'"
                
                email = email_match.group(0)
                result = self.assign_work_item(work_item_id, email)
                
                if "error" in result:
                    return f"❌ Failed to assign work item #{work_item_id}: {result['error']}"
                
                title = result.get("fields", {}).get("System.Title", "Unknown")
                assigned_to = result.get("fields", {}).get("System.AssignedTo", {})
                assigned_name = assigned_to.get("displayName", email) if isinstance(assigned_to, dict) else email
                return f"✅ Assigned work item #{work_item_id}: '{title}'\n   Assigned To: {assigned_name}"
            
            # Update priority
            elif "priority" in user_request_lower:
                # Extract priority
                priority_map = {
                    "high": 1, "1": 1,
                    "medium": 2, "2": 2,
                    "low": 3, "3": 3,
                    "very low": 4, "4": 4
                }
                
                new_priority = None
                for key, value in priority_map.items():
                    if key in user_request_lower:
                        new_priority = value
                        break
                
                if not new_priority:
                    return f"❌ Please specify priority: 1 (High), 2 (Medium), 3 (Low), or 4 (Very Low)\nExample: 'set work item {work_item_id} priority to high'"
                
                result = self.update_work_item_priority(work_item_id, new_priority)
                
                if "error" in result:
                    return f"❌ Failed to update work item #{work_item_id}: {result['error']}"
                
                title = result.get("fields", {}).get("System.Title", "Unknown")
                priority_names = {1: "High", 2: "Medium", 3: "Low", 4: "Very Low"}
                return f"✅ Updated work item #{work_item_id}: '{title}'\n   New Priority: {priority_names.get(new_priority, new_priority)}"
            
            # Update title
            elif "title" in user_request_lower or "rename" in user_request_lower:
                # Extract new title (everything after "to")
                if " to " in user_request_lower:
                    new_title = user_request.split(" to ", 1)[1].strip().strip('"\'')
                else:
                    return f"❌ Please specify new title\nExample: 'change work item {work_item_id} title to New Task Name'"
                
                result = self.update_work_item_title(work_item_id, new_title)
                
                if "error" in result:
                    return f"❌ Failed to update work item #{work_item_id}: {result['error']}"
                
                return f"✅ Updated work item #{work_item_id}\n   New Title: '{new_title}'"
            
            # Update description
            elif "description" in user_request_lower:
                # Extract new description (everything after "to")
                if " to " in user_request_lower:
                    new_description = user_request.split(" to ", 1)[1].strip().strip('"\'')
                else:
                    return f"❌ Please specify new description\nExample: 'change work item {work_item_id} description to New description text'"
                
                result = self.update_work_item_description(work_item_id, new_description)
                
                if "error" in result:
                    return f"❌ Failed to update work item #{work_item_id}: {result['error']}"
                
                title = result.get("fields", {}).get("System.Title", "Unknown")
                return f"✅ Updated work item #{work_item_id}: '{title}'\n   Description updated successfully"
            
            else:
                return f"""❌ I can update work items in these ways:

📊 Status: "change work item {work_item_id if work_item_id else 'X'} status to active"
👤 Assignment: "assign work item {work_item_id if work_item_id else 'X'} to user@example.com"
⚡ Priority: "set work item {work_item_id if work_item_id else 'X'} priority to high"
📝 Title: "change work item {work_item_id if work_item_id else 'X'} title to New Title"
📄 Description: "update work item {work_item_id if work_item_id else 'X'} description to New description"

What would you like to update?"""
        
        # Handle specific questions about work items
        if work_item_id and any(keyword in user_request_lower for keyword in ["status", "state", "assigned", "who", "priority", "what", "describe", "tell me about", "details"]):
            result = self.get_work_item_by_id(work_item_id)
            
            if "error" in result or not result.get("fields"):
                return f"❌ Could not find work item #{work_item_id}"
            
            fields = result.get("fields", {})
            
            # Determine what specific information is being asked
            if "status" in user_request_lower or "state" in user_request_lower:
                state = fields.get("System.State", "Unknown")
                title = fields.get("System.Title", "Unknown")
                return f"📊 Work Item #{work_item_id}: '{title}'\n   Status: {state}"
            
            elif "assigned" in user_request_lower or "who" in user_request_lower:
                assigned_to = fields.get("System.AssignedTo", {})
                if isinstance(assigned_to, dict):
                    assigned_name = assigned_to.get("displayName", "Unassigned")
                else:
                    assigned_name = "Unassigned"
                title = fields.get("System.Title", "Unknown")
                return f"👤 Work Item #{work_item_id}: '{title}'\n   Assigned To: {assigned_name}"
            
            elif "priority" in user_request_lower:
                priority = fields.get("Microsoft.VSTS.Common.Priority", "Not set")
                title = fields.get("System.Title", "Unknown")
                return f"⚡ Work Item #{work_item_id}: '{title}'\n   Priority: {priority}"
            
            elif "type" in user_request_lower:
                item_type = fields.get("System.WorkItemType", "Unknown")
                title = fields.get("System.Title", "Unknown")
                return f"📂 Work Item #{work_item_id}: '{title}'\n   Type: {item_type}"
            
            elif "description" in user_request_lower or "about" in user_request_lower or "details" in user_request_lower or "describe" in user_request_lower or "tell me" in user_request_lower:
                # Show full details
                return self._format_response(result)
            
            else:
                # Default to showing status and assignment
                state = fields.get("System.State", "Unknown")
                assigned_to = fields.get("System.AssignedTo", {})
                assigned_name = assigned_to.get("displayName", "Unassigned") if isinstance(assigned_to, dict) else "Unassigned"
                title = fields.get("System.Title", "Unknown")
                item_type = fields.get("System.WorkItemType", "Unknown")
                
                return f"📋 Work Item #{work_item_id}: '{title}'\n   Type: {item_type}\n   Status: {state}\n   Assigned To: {assigned_name}"
        
        # Handle general work item queries
        elif "work item" in user_request_lower or "task" in user_request_lower or "bug" in user_request_lower or "issue" in user_request_lower:
            if work_item_id:
                # Get specific work item
                result = self.get_work_item_by_id(work_item_id)
            else:
                # Get list of work items
                result = self.get_work_items()
            
        elif "pull request" in user_request_lower or "pr" in user_request_lower:
            result = self.get_pull_requests()
            
        elif "repository" in user_request_lower or "repo" in user_request_lower:
            result = self.get_repositories()
            
        elif "pipeline" in user_request_lower:
            result = self.get_pipelines()
            
        elif "build" in user_request_lower:
            result = self.get_builds()
            
        elif "search" in user_request_lower or "find" in user_request_lower:
            # Extract search term (simplified)
            if "for" in user_request_lower:
                search_term = user_request.split("for")[-1].strip().strip('"\'')
            else:
                # Take last word as search term
                search_term = user_request.split()[-1].strip('"\'')
            result = self.search_code(search_term)
            
        else:
            return """I can help you with:

📋 Work Items - View:
   - "Show me recent work items"
   - "Get work item 5"
   - "What's the status of work item 2?"
   - "Who is assigned to work item 3?"
   - "Tell me about work item 4"

✏️ Work Items - Edit:
   - "Change work item 2 status to active"
   - "Assign work item 3 to user@example.com"
   - "Set work item 1 priority to high"
   - "Update work item 4 title to New Title"
   - "Change work item 5 description to New text"

🔀 Pull Requests:
   - "Show active pull requests"

📦 Repositories:
   - "List all repositories"

🚀 Pipelines & Builds:
   - "Show me pipelines"
   - "Show recent builds"

🔍 Code Search:
   - "Search for authentication in code"

Just ask naturally - I'll understand! 😊"""
        
        return self._format_response(result)
    
    def _format_response(self, data: Dict[str, Any]) -> str:
        """Format API response for human-readable output"""
        if "error" in data:
            return f"Error: {data['error']}"
        
        # Format work items
        if "value" in data and isinstance(data["value"], list):
            items = data["value"]
            
            if not items:
                return "No items found."
            
            # Detect what type of items we have
            first_item = items[0]
            
            # Work Items
            if "fields" in first_item and "System.WorkItemType" in first_item.get("fields", {}):
                output = [f"\n📋 Found {len(items)} work item(s):\n"]
                output.append("=" * 80)
                
                for item in items:
                    fields = item.get("fields", {})
                    item_id = item.get("id", "N/A")
                    title = fields.get("System.Title", "No title")
                    item_type = fields.get("System.WorkItemType", "Unknown")
                    state = fields.get("System.State", "Unknown")
                    priority = fields.get("Microsoft.VSTS.Common.Priority", "N/A")
                    assigned_to = fields.get("System.AssignedTo", {})
                    assigned_name = assigned_to.get("displayName", "Unassigned") if isinstance(assigned_to, dict) else "Unassigned"
                    
                    output.append(f"\n🔷 Work Item #{item_id}")
                    output.append(f"   Title: {title}")
                    output.append(f"   Type: {item_type}")
                    output.append(f"   State: {state}")
                    output.append(f"   Priority: {priority}")
                    output.append(f"   Assigned To: {assigned_name}")
                    output.append(f"   Link: https://dev.azure.com/{self.config.organization}/{self.config.project}/_workitems/edit/{item_id}")
                    output.append("-" * 80)
                
                return "\n".join(output)
            
            # Repositories
            elif "name" in first_item and "defaultBranch" in first_item:
                output = [f"\n📦 Found {len(items)} repository(ies):\n"]
                output.append("=" * 80)
                
                for repo in items:
                    name = repo.get("name", "N/A")
                    repo_id = repo.get("id", "N/A")
                    default_branch = repo.get("defaultBranch", "N/A").replace("refs/heads/", "")
                    url = repo.get("webUrl", "N/A")
                    size = repo.get("size", 0)
                    
                    output.append(f"\n📁 {name}")
                    output.append(f"   ID: {repo_id}")
                    output.append(f"   Default Branch: {default_branch}")
                    output.append(f"   Size: {size} bytes")
                    output.append(f"   URL: {url}")
                    output.append("-" * 80)
                
                return "\n".join(output)
            
            # Pull Requests
            elif "pullRequestId" in first_item:
                output = [f"\n🔀 Found {len(items)} pull request(s):\n"]
                output.append("=" * 80)
                
                for pr in items:
                    pr_id = pr.get("pullRequestId", "N/A")
                    title = pr.get("title", "No title")
                    status = pr.get("status", "Unknown")
                    created_by = pr.get("createdBy", {}).get("displayName", "Unknown")
                    source_branch = pr.get("sourceRefName", "").replace("refs/heads/", "")
                    target_branch = pr.get("targetRefName", "").replace("refs/heads/", "")
                    
                    output.append(f"\n🔀 PR #{pr_id}")
                    output.append(f"   Title: {title}")
                    output.append(f"   Status: {status}")
                    output.append(f"   Created By: {created_by}")
                    output.append(f"   {source_branch} → {target_branch}")
                    output.append("-" * 80)
                
                return "\n".join(output)
            
            # Builds
            elif "buildNumber" in first_item or "definition" in first_item:
                output = [f"\n🏗️ Found {len(items)} build(s):\n"]
                output.append("=" * 80)
                
                for build in items:
                    build_id = build.get("id", "N/A")
                    build_number = build.get("buildNumber", "N/A")
                    status = build.get("status", "Unknown")
                    result = build.get("result", "In Progress")
                    definition = build.get("definition", {}).get("name", "Unknown")
                    
                    output.append(f"\n🏗️ Build #{build_id}")
                    output.append(f"   Build Number: {build_number}")
                    output.append(f"   Definition: {definition}")
                    output.append(f"   Status: {status}")
                    output.append(f"   Result: {result}")
                    output.append("-" * 80)
                
                return "\n".join(output)
            
            # Pipelines
            elif "folder" in first_item or "_links" in first_item:
                output = [f"\n🚀 Found {len(items)} pipeline(s):\n"]
                output.append("=" * 80)
                
                for pipeline in items:
                    pipeline_id = pipeline.get("id", "N/A")
                    name = pipeline.get("name", "Unknown")
                    folder = pipeline.get("folder", "/")
                    
                    output.append(f"\n🚀 Pipeline #{pipeline_id}")
                    output.append(f"   Name: {name}")
                    output.append(f"   Folder: {folder}")
                    output.append("-" * 80)
                
                return "\n".join(output)
        
        # Single work item
        if "fields" in data and "System.WorkItemType" in data.get("fields", {}):
            fields = data.get("fields", {})
            item_id = data.get("id", "N/A")
            
            output = ["\n" + "=" * 80]
            output.append(f"📋 WORK ITEM #{item_id}")
            output.append("=" * 80)
            output.append(f"\n📌 Title: {fields.get('System.Title', 'No title')}")
            output.append(f"📂 Type: {fields.get('System.WorkItemType', 'Unknown')}")
            output.append(f"🎯 State: {fields.get('System.State', 'Unknown')}")
            output.append(f"⚡ Priority: {fields.get('Microsoft.VSTS.Common.Priority', 'N/A')}")
            
            assigned_to = fields.get("System.AssignedTo", {})
            assigned_name = assigned_to.get("displayName", "Unassigned") if isinstance(assigned_to, dict) else "Unassigned"
            output.append(f"👤 Assigned To: {assigned_name}")
            
            created_by = fields.get("System.CreatedBy", {})
            created_name = created_by.get("displayName", "Unknown") if isinstance(created_by, dict) else "Unknown"
            output.append(f"✍️ Created By: {created_name}")
            
            created_date = fields.get("System.CreatedDate", "Unknown")
            output.append(f"📅 Created: {created_date}")
            
            description = fields.get("System.Description", "No description")
            if description and description != "No description":
                # Clean HTML tags from description
                import re
                clean_desc = re.sub('<[^<]+?>', '', description)
                output.append(f"\n📝 Description:\n   {clean_desc[:200]}...")
            
            output.append(f"\n🔗 Link: https://dev.azure.com/{self.config.organization}/{self.config.project}/_workitems/edit/{item_id}")
            output.append("=" * 80)
            
            return "\n".join(output)
        
        # Fallback to JSON for unknown formats
        return json.dumps(data, indent=2)


def main():
    """Example usage"""
    # Configuration
    config = AzureDevOpsConfig(
        organization="your-organization",
        project="your-project",
        personal_access_token="your-pat-token"
    )
    
    # Create agent
    agent = AzureDevOpsAgent(config)
    
    # Example queries
    print("=== Example 1: Get recent work items ===")
    response = agent.query("Show me recent work items")
    print(response)
    
    print("\n=== Example 2: Get repositories ===")
    response = agent.query("List all repositories")
    print(response)
    
    print("\n=== Example 3: Get pull requests ===")
    response = agent.query("Show me active pull requests")
    print(response)


if __name__ == "__main__":
    main()
