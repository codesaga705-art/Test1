from ..const import mcp_fetch_data_server_url
from ..get_mcp_tools import get_data_fetch_tools


async def ingestion_node(state):
    """
    Fetch all necessary data:
    1. Historical data (all POs, GRs, invoices, etc.)
    2. Specific transaction data (PO, GR, Invoice for the given invoice_id)
    """
    mcp_url = mcp_fetch_data_server_url 
    tools = await get_data_fetch_tools(mcp_url)
    
    # Fetch historical data
    historical_data = {}
    for tool in tools:
        try:
            historical_data[tool.name[6:]] = await tool.ainvoke({})
        except Exception as e:
            print(f"Warning: Failed to fetch {tool.name}: {e}")
            historical_data[tool.name[6:]] = []
    
    # Extract specific transaction data from historical data
    invoice_id = state.invoice_id
    
    # Initialize with empty dicts to avoid None values
    po_data = {}
    gr_data = {}
    invoice_data = {}
    
    # Try to find the specific invoice
    invoices = historical_data.get("invoices", [])
    if isinstance(invoices, list) and invoices:
        # Find invoice matching invoice_id
        matching_invoice = None
        for inv in invoices:
            if inv.get("invoice_number") == invoice_id:
                matching_invoice = inv
                break
        
        # If no match, use the first invoice as example
        if matching_invoice:
            invoice_data = matching_invoice
        elif invoices:
            invoice_data = invoices[0]  # Use first invoice as example
            print(f"Invoice {invoice_id} not found, using {invoice_data.get('invoice_number')}")
        
        # Find related PO and GR
        if invoice_data:
            po_number = invoice_data.get("po_number")
            
            # Find PO
            pos = historical_data.get("purchase_orders", [])
            if isinstance(pos, list):
                for po in pos:
                    if po.get("po_number") == po_number:
                        po_data = po
                        break
            
            # Find GR
            grs = historical_data.get("goods_receipts", [])
            if isinstance(grs, list):
                for gr in grs:
                    if gr.get("po_number") == po_number:
                        gr_data = gr
                        break
    
    return {
        "historical_data": historical_data,
        "po_data": po_data,
        "gr_data": gr_data,
        "invoice_data": invoice_data
    }