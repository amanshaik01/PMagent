"""
Check Valid States for Work Items
This helps you see what states are available for your work item types
"""

import requests
import base64
import os
from dotenv import load_dotenv

load_dotenv()

org = os.getenv("AZURE_DEVOPS_ORG")
project = os.getenv("AZURE_DEVOPS_PROJECT")
pat = os.getenv("AZURE_DEVOPS_PAT")

# Create auth
auth_bytes = f":{pat}".encode('ascii')
b64_auth = base64.b64encode(auth_bytes).decode('ascii')

headers = {
    "Authorization": f"Basic {b64_auth}",
    "Content-Type": "application/json"
}

print("=" * 70)
print("CHECKING WORK ITEM STATES")
print("=" * 70)

# Get work item types
url = f"https://dev.azure.com/{org}/{project}/_apis/wit/workitemtypes"
response = requests.get(url, headers=headers, params={"api-version": "7.1"})

if response.status_code == 200:
    work_item_types = response.json().get("value", [])
    
    print(f"\nFound {len(work_item_types)} work item types:\n")
    
    for wit in work_item_types:
        name = wit.get("name")
        print(f"\n📋 {name}")
        print("-" * 70)
        
        # Get states for this work item type
        states = wit.get("states", [])
        if states:
            print("   Valid States:")
            for state in states:
                print(f"   - {state}")
        else:
            print("   No states found")
            
else:
    print(f"Error: {response.status_code}")
    print(response.text)

print("\n" + "=" * 70)
print("Use these exact state names when updating work items!")
print("=" * 70)

input("\nPress Enter to exit...")
