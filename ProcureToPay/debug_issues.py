"""
Debug script to identify import issues in the P2P system
Run this from the ProcureToPay directory: python debug_imports.py
"""

import sys
import os
from pathlib import Path

print("=" * 70)
print("P2P SYSTEM IMPORT DIAGNOSTICS")
print("=" * 70)

# 1. Check current directory
print(f"\n1. Current Directory: {os.getcwd()}")

# 2. Check Python path
print(f"\n2. Python Path:")
for i, path in enumerate(sys.path, 1):
    print(f"   {i}. {path}")

# 3. Check if langgraph_dashboard exists
print(f"\n3. Package Structure Check:")
base_dir = Path(".")
package_dir = base_dir / "langgraph_dashboard"

if package_dir.exists():
    print(f"   ✅ langgraph_dashboard/ exists")
    
    # Check for __init__.py
    init_file = package_dir / "__init__.py"
    if init_file.exists():
        print(f"   ✅ __init__.py exists")
        print(f"      Content preview:")
        with open(init_file, 'r') as f:
            content = f.read()
            print(f"      {content[:200]}")
    else:
        print(f"   ❌ __init__.py MISSING - This is the problem!")
        print(f"      CREATE: langgraph_dashboard/__init__.py")
    
    # Check key files
    key_files = [
        "langgraph.py",
        "const.py",
        "get_mcp_tools.py",
        "prompts.py",
        "agents/ingestion_agent.py",
    ]
    
    print(f"\n   Key Files:")
    for file in key_files:
        file_path = package_dir / file
        exists = file_path.exists()
        symbol = "✅" if exists else "❌"
        print(f"      {symbol} {file}")
else:
    print(f"   ❌ langgraph_dashboard/ NOT FOUND!")
    print(f"      Expected at: {package_dir.absolute()}")

# 4. Try importing
print(f"\n4. Import Test:")

print(f"\n   Attempt 1: Import langgraph_dashboard")
try:
    import langgraph_dashboard
    print(f"   ✅ langgraph_dashboard imported")
    print(f"      Module location: {langgraph_dashboard.__file__}")
    print(f"      Available attributes: {dir(langgraph_dashboard)}")
except Exception as e:
    print(f"   ❌ Failed: {type(e).__name__}: {e}")

print(f"\n   Attempt 2: Import compiled_workflow")
try:
    from langgraph_dashboard.langgraph import compiled_workflow, P2PState
    print(f"   ✅ compiled_workflow imported successfully!")
    print(f"      Type: {type(compiled_workflow)}")
    print(f"      P2PState: {P2PState}")
except Exception as e:
    print(f"   ❌ Failed: {type(e).__name__}: {e}")
    import traceback
    print(f"\n   Full traceback:")
    traceback.print_exc()

print(f"\n   Attempt 3: Direct import from langgraph.py")
try:
    from langgraph_dashboard import langgraph as lg_module
    print(f"   ✅ langgraph module imported")
    print(f"      Available: {[x for x in dir(lg_module) if not x.startswith('_')]}")
    
    if hasattr(lg_module, 'compiled_workflow'):
        print(f"   ✅ compiled_workflow found in module")
    else:
        print(f"   ❌ compiled_workflow NOT found in module")
        print(f"      This means the workflow wasn't compiled properly")
except Exception as e:
    print(f"   ❌ Failed: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

# 5. Check dependencies
print(f"\n5. Dependency Check:")
dependencies = [
    "fastapi",
    "langgraph",
    "langchain_core",
    "langchain_mcp_adapters",
    "pydantic",
]

for dep in dependencies:
    try:
        __import__(dep)
        print(f"   ✅ {dep}")
    except ImportError:
        print(f"   ❌ {dep} - MISSING! Run: pip install {dep}")

# 6. Check for syntax errors in langgraph.py
print(f"\n6. Syntax Check of langgraph.py:")
lg_file = package_dir / "langgraph.py"
if lg_file.exists():
    try:
        with open(lg_file, 'r') as f:
            code = f.read()
            compile(code, str(lg_file), 'exec')
        print(f"   ✅ No syntax errors")
    except SyntaxError as e:
        print(f"   ❌ Syntax error found!")
        print(f"      Line {e.lineno}: {e.msg}")
        print(f"      {e.text}")
else:
    print(f"   ❌ langgraph.py not found")

print("\n" + "=" * 70)
print("DIAGNOSIS COMPLETE")
print("=" * 70)

# Provide fix recommendations
print("\n📋 RECOMMENDED FIXES:\n")

if not (package_dir / "__init__.py").exists():
    print("1. CREATE langgraph_dashboard/__init__.py with this content:")
    print("-" * 70)
    print("""from .langgraph import compiled_workflow, P2PState

__all__ = ['compiled_workflow', 'P2PState']
""")
    print("-" * 70)

print("\n2. FIX langgraph_dashboard/agents/ingestion_agent.py:")
print("   Change line 3 from:")
print("      from get_mcp_tools import get_data_fetch_tools")
print("   To:")
print("      from ..get_mcp_tools import get_data_fetch_tools")

print("\n3. Ensure MCP servers are running:")
print("   Terminal 1: cd langgraph_dashboard/mcp-servers && python fetch_data_server.py")
print("   Terminal 2: cd langgraph_dashboard/mcp-servers && python run_ML_tools.py")

print("\n4. Then restart FastAPI:")
print("   python fastapi_backend.py")

print("\n" + "=" * 70)