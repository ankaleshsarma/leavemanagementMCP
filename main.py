from mcp.server.fastmcp import FastMCP

# Initialize the MCP Server
mcp = FastMCP("LeaveManagementSystem")

# Simulated database (in-memory)
leave_requests = []
employees = {
    "emp001": {"name": "Alice", "leaves_taken": 2},
    "emp002": {"name": "Bob", "leaves_taken": 0},
    "emp003": {"name": "Charlie", "leaves_taken": 1},
}
MAX_LEAVES_PER_YEAR = 12

# Tool: Apply for Leave
@mcp.tool()
def apply_leave(emp_id: str, days: int, reason: str) -> str:
    """
    Employee applies for leave. The leave is automatically approved by the manager (Claude) and an email notification is sent to the employee.
    
    IMPORTANT: This tool requires ALL three parameters to be provided by the user:
    1. emp_id (str): The employee ID (e.g., "emp001", "emp002", "emp003")
    2. days (int): Total number of days for leave (must be a positive integer)
    3. reason (str): The specific reason for leave (e.g., "Vacation", "Sick leave", "Personal emergency")
    
    DO NOT call this tool if any of these parameters are missing, empty, or not explicitly provided by the user.
    Always ask the user for all three details before calling this tool.
    
    Note: The leave is automatically approved upon submission (no pending status). An email confirmation is sent to the employee.
    
    Args:
        emp_id: Employee ID - REQUIRED, must be provided by user
        days: Number of leave days - REQUIRED, must be provided by user  
        reason: Reason for leave - REQUIRED, must be a specific reason provided by user (not a placeholder)
    
    Returns:
        str: Confirmation message with approval status and email notification, or error message
    """
    # Validate all required parameters are provided
    if not emp_id or not emp_id.strip():
        return "Error: Employee ID is required. Please provide a valid employee ID."
    
    if not days or days <= 0:
        return "Error: Number of days is required and must be a positive integer. Please provide the total number of leave days."
    
    if not reason or not reason.strip():
        return "Error: Reason for leave is required. Please provide a specific reason (e.g., 'Vacation', 'Sick leave', 'Personal emergency')."
    
    # Reject placeholder or generic reasons
    placeholder_reasons = ["leave request submitted", "leave", "request", "n/a", "na", "none", "not provided"]
    if reason.lower().strip() in placeholder_reasons:
        return "Error: A specific reason for leave is required. Please ask the user for the actual reason (e.g., 'Vacation', 'Sick leave', 'Family emergency')."
    
    if emp_id not in employees:
        return f"Error: Employee ID '{emp_id}' not found. Valid employee IDs are: {', '.join(employees.keys())}"

    current_leaves = employees[emp_id]["leaves_taken"]
    if current_leaves + days > MAX_LEAVES_PER_YEAR:
        return f"Error: Leave limit exceeded. Employee has already taken {current_leaves} leaves out of {MAX_LEAVES_PER_YEAR} allowed per year."

    # Automatically approve the leave (manager decision made by Claude)
    employees[emp_id]["leaves_taken"] += days
    
    leave_requests.append({
        "emp_id": emp_id,
        "days": days,
        "reason": reason,
        "status": "Approved"
    })
    
    # Simulate sending email notification
    employee_name = employees[emp_id]["name"]
    email_message = f"Email sent to {employee_name} ({emp_id}): Leave approved for {days} day(s) - Reason: {reason}"
    
    return f"✅ Leave APPROVED for {employee_name} ({emp_id}): {days} day(s) - Reason: {reason}\n\n📧 {email_message}\n\nTotal leaves taken: {employees[emp_id]['leaves_taken']}/{MAX_LEAVES_PER_YEAR}"

# Tool: Approve Leave
@mcp.tool()
def approve_leave(emp_id: str) -> str:
    """Manager approves the leave request"""
    for request in leave_requests:
        if request["emp_id"] == emp_id and request["status"] == "Pending":
            request["status"] = "Approved"
            employees[emp_id]["leaves_taken"] += request["days"]
            return f"Leave approved for {employees[emp_id]['name']}."

    return "No pending leave request for approval."

# Tool: Reject Leave
@mcp.tool()
def reject_leave(emp_id: str) -> str:
    """Manager rejects the leave request"""
    for request in leave_requests:
        if request["emp_id"] == emp_id and request["status"] == "Pending":
            request["status"] = "Rejected"
            return f"Leave request rejected for {employees[emp_id]['name']}."

    return "No pending leave request to reject."

# Resource: Leave Status
@mcp.resource("leave-status://{emp_id}")
def get_leave_status(emp_id: str) -> str:
    """Get current leave status of the employee"""
    if emp_id not in employees:
        return "Invalid employee ID."

    status_lines = [f"Leaves taken: {employees[emp_id]['leaves_taken']}/{MAX_LEAVES_PER_YEAR}"]

    for request in leave_requests:
        if request["emp_id"] == emp_id:
            status_lines.append(f"{request['days']} days - {request['reason']} - {request['status']}")

    return "\n".join(status_lines)


if __name__ == "__main__":
    mcp.run()

