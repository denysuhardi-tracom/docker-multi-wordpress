#!/usr/bin/env python3
"""
Frappe HR MCP Server
A comprehensive Model Context Protocol server for interacting with Frappe HR instances.
Supports employee management, leave tracking, attendance, payroll, and more.
"""

import os
import json
import logging
from typing import Any, Optional, Dict, List
from datetime import datetime, date
import httpx
from mcp.server.fastmcp import FastMCP

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("Frappe HR")

# Frappe HR Configuration
FRAPPE_URL = os.getenv("FRAPPE_URL", "https://shivankittech.frappehr.com")
FRAPPE_API_KEY = os.getenv("FRAPPE_API_KEY", "")
FRAPPE_API_SECRET = os.getenv("FRAPPE_API_SECRET", "")

# HTTP client configuration
client = httpx.AsyncClient(timeout=30.0)


class FrappeHRClient:
    """Client for interacting with Frappe HR API"""

    def __init__(self, base_url: str, api_key: str, api_secret: str):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.api_secret = api_secret
        self.auth_token = f"{api_key}:{api_secret}"

    def get_headers(self) -> Dict[str, str]:
        """Get authentication headers for API requests"""
        return {
            "Authorization": f"token {self.auth_token}",
            "Content-Type": "application/json"
        }

    async def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """Make GET request to Frappe API"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = await client.get(url, headers=self.get_headers(), params=params or {})
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"HTTP error: {e}")
            raise

    async def post(self, endpoint: str, data: Dict) -> Dict:
        """Make POST request to Frappe API"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = await client.post(url, headers=self.get_headers(), json=data)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"HTTP error: {e}")
            raise

    async def put(self, endpoint: str, data: Dict) -> Dict:
        """Make PUT request to Frappe API"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = await client.put(url, headers=self.get_headers(), json=data)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"HTTP error: {e}")
            raise

    async def delete(self, endpoint: str) -> Dict:
        """Make DELETE request to Frappe API"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = await client.delete(url, headers=self.get_headers())
            response.raise_for_status()
            return response.json() if response.content else {"message": "Deleted successfully"}
        except httpx.HTTPError as e:
            logger.error(f"HTTP error: {e}")
            raise


# Initialize Frappe HR client
hr_client = FrappeHRClient(FRAPPE_URL, FRAPPE_API_KEY, FRAPPE_API_SECRET)


# ============================================================================
# EMPLOYEE MANAGEMENT TOOLS
# ============================================================================

@mcp.tool()
async def list_employees(
    filters: Optional[str] = None,
    fields: Optional[str] = None,
    limit_start: int = 0,
    limit_page_length: int = 20
) -> str:
    """
    List all employees in Frappe HR.

    Args:
        filters: JSON string of filters (e.g., '{"status": "Active"}')
        fields: Comma-separated list of fields to return (e.g., 'name,employee_name,department')
        limit_start: Starting index for pagination
        limit_page_length: Number of records to return

    Returns:
        JSON string containing list of employees
    """
    params = {
        "limit_start": limit_start,
        "limit_page_length": limit_page_length
    }

    if filters:
        params["filters"] = filters
    if fields:
        params["fields"] = json.dumps(fields.split(','))

    result = await hr_client.get("/api/resource/Employee", params)
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_employee(employee_id: str) -> str:
    """
    Get detailed information about a specific employee.

    Args:
        employee_id: Employee ID or name

    Returns:
        JSON string containing employee details
    """
    result = await hr_client.get(f"/api/resource/Employee/{employee_id}")
    return json.dumps(result, indent=2)


@mcp.tool()
async def create_employee(
    employee_name: str,
    first_name: str,
    last_name: str,
    gender: str,
    date_of_birth: str,
    date_of_joining: str,
    company: str,
    department: Optional[str] = None,
    designation: Optional[str] = None,
    employment_type: Optional[str] = None,
    personal_email: Optional[str] = None,
    cell_number: Optional[str] = None
) -> str:
    """
    Create a new employee record.

    Args:
        employee_name: Full name of employee
        first_name: First name
        last_name: Last name
        gender: Gender (Male/Female/Other)
        date_of_birth: Date of birth (YYYY-MM-DD)
        date_of_joining: Joining date (YYYY-MM-DD)
        company: Company name
        department: Department name
        designation: Job designation
        employment_type: Employment type (Full-time/Part-time/Contract/etc)
        personal_email: Personal email address
        cell_number: Mobile number

    Returns:
        JSON string containing created employee details
    """
    data = {
        "employee_name": employee_name,
        "first_name": first_name,
        "last_name": last_name,
        "gender": gender,
        "date_of_birth": date_of_birth,
        "date_of_joining": date_of_joining,
        "company": company
    }

    if department:
        data["department"] = department
    if designation:
        data["designation"] = designation
    if employment_type:
        data["employment_type"] = employment_type
    if personal_email:
        data["personal_email"] = personal_email
    if cell_number:
        data["cell_number"] = cell_number

    result = await hr_client.post("/api/resource/Employee", data)
    return json.dumps(result, indent=2)


@mcp.tool()
async def update_employee(employee_id: str, updates: str) -> str:
    """
    Update an employee record.

    Args:
        employee_id: Employee ID or name
        updates: JSON string of fields to update (e.g., '{"department": "IT", "designation": "Senior Developer"}')

    Returns:
        JSON string containing updated employee details
    """
    update_data = json.loads(updates)
    result = await hr_client.put(f"/api/resource/Employee/{employee_id}", update_data)
    return json.dumps(result, indent=2)


# ============================================================================
# LEAVE MANAGEMENT TOOLS
# ============================================================================

@mcp.tool()
async def list_leave_applications(
    employee: Optional[str] = None,
    status: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    limit: int = 20
) -> str:
    """
    List leave applications with optional filters.

    Args:
        employee: Filter by employee ID
        status: Filter by status (Open/Approved/Rejected/Cancelled)
        from_date: Filter leave applications from this date (YYYY-MM-DD)
        to_date: Filter leave applications to this date (YYYY-MM-DD)
        limit: Maximum number of records to return

    Returns:
        JSON string containing list of leave applications
    """
    filters = {}
    if employee:
        filters["employee"] = employee
    if status:
        filters["status"] = status
    if from_date:
        filters["from_date"] = [">=", from_date]
    if to_date:
        filters["to_date"] = ["<=", to_date]

    params = {
        "limit_page_length": limit
    }
    if filters:
        params["filters"] = json.dumps(filters)

    result = await hr_client.get("/api/resource/Leave Application", params)
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_leave_application(leave_application_id: str) -> str:
    """
    Get details of a specific leave application.

    Args:
        leave_application_id: Leave Application ID

    Returns:
        JSON string containing leave application details
    """
    result = await hr_client.get(f"/api/resource/Leave Application/{leave_application_id}")
    return json.dumps(result, indent=2)


@mcp.tool()
async def create_leave_application(
    employee: str,
    leave_type: str,
    from_date: str,
    to_date: str,
    description: Optional[str] = None,
    half_day: bool = False,
    half_day_date: Optional[str] = None
) -> str:
    """
    Create a new leave application.

    Args:
        employee: Employee ID
        leave_type: Type of leave (e.g., 'Sick Leave', 'Casual Leave', 'Privilege Leave')
        from_date: Start date of leave (YYYY-MM-DD)
        to_date: End date of leave (YYYY-MM-DD)
        description: Reason for leave
        half_day: Whether it's a half day leave
        half_day_date: Date for half day (YYYY-MM-DD)

    Returns:
        JSON string containing created leave application
    """
    data = {
        "employee": employee,
        "leave_type": leave_type,
        "from_date": from_date,
        "to_date": to_date,
        "half_day": 1 if half_day else 0
    }

    if description:
        data["description"] = description
    if half_day_date:
        data["half_day_date"] = half_day_date

    result = await hr_client.post("/api/resource/Leave Application", data)
    return json.dumps(result, indent=2)


@mcp.tool()
async def approve_leave_application(leave_application_id: str, leave_approver: str) -> str:
    """
    Approve a leave application.

    Args:
        leave_application_id: Leave Application ID
        leave_approver: Approver's user ID

    Returns:
        JSON string containing updated leave application
    """
    data = {
        "status": "Approved",
        "leave_approver": leave_approver
    }
    result = await hr_client.put(f"/api/resource/Leave Application/{leave_application_id}", data)
    return json.dumps(result, indent=2)


@mcp.tool()
async def reject_leave_application(leave_application_id: str, leave_approver: str, reason: Optional[str] = None) -> str:
    """
    Reject a leave application.

    Args:
        leave_application_id: Leave Application ID
        leave_approver: Approver's user ID
        reason: Reason for rejection

    Returns:
        JSON string containing updated leave application
    """
    data = {
        "status": "Rejected",
        "leave_approver": leave_approver
    }
    if reason:
        data["reason_for_rejection"] = reason

    result = await hr_client.put(f"/api/resource/Leave Application/{leave_application_id}", data)
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_leave_balance(employee: str, leave_type: Optional[str] = None) -> str:
    """
    Get leave balance for an employee.

    Args:
        employee: Employee ID
        leave_type: Specific leave type (optional)

    Returns:
        JSON string containing leave balance information
    """
    filters = {"employee": employee}
    if leave_type:
        filters["leave_type"] = leave_type

    params = {"filters": json.dumps(filters)}
    result = await hr_client.get("/api/resource/Leave Allocation", params)
    return json.dumps(result, indent=2)


# ============================================================================
# ATTENDANCE TOOLS
# ============================================================================

@mcp.tool()
async def list_attendance(
    employee: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 50
) -> str:
    """
    List attendance records with filters.

    Args:
        employee: Filter by employee ID
        from_date: Start date (YYYY-MM-DD)
        to_date: End date (YYYY-MM-DD)
        status: Attendance status (Present/Absent/Half Day/On Leave/Work From Home)
        limit: Maximum number of records

    Returns:
        JSON string containing attendance records
    """
    filters = {}
    if employee:
        filters["employee"] = employee
    if from_date:
        filters["attendance_date"] = [">=", from_date]
    if to_date:
        if "attendance_date" in filters:
            filters["attendance_date"] = [["between", [from_date, to_date]]]
        else:
            filters["attendance_date"] = ["<=", to_date]
    if status:
        filters["status"] = status

    params = {"limit_page_length": limit}
    if filters:
        params["filters"] = json.dumps(filters)

    result = await hr_client.get("/api/resource/Attendance", params)
    return json.dumps(result, indent=2)


@mcp.tool()
async def mark_attendance(
    employee: str,
    attendance_date: str,
    status: str,
    company: str,
    shift: Optional[str] = None,
    leave_application: Optional[str] = None
) -> str:
    """
    Mark attendance for an employee.

    Args:
        employee: Employee ID
        attendance_date: Date (YYYY-MM-DD)
        status: Status (Present/Absent/Half Day/On Leave/Work From Home)
        company: Company name
        shift: Shift name (optional)
        leave_application: Leave application reference (optional)

    Returns:
        JSON string containing attendance record
    """
    data = {
        "employee": employee,
        "attendance_date": attendance_date,
        "status": status,
        "company": company
    }

    if shift:
        data["shift"] = shift
    if leave_application:
        data["leave_application"] = leave_application

    result = await hr_client.post("/api/resource/Attendance", data)
    return json.dumps(result, indent=2)


# ============================================================================
# PAYROLL TOOLS
# ============================================================================

@mcp.tool()
async def list_salary_slips(
    employee: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 20
) -> str:
    """
    List salary slips with filters.

    Args:
        employee: Filter by employee ID
        start_date: Filter from this date (YYYY-MM-DD)
        end_date: Filter to this date (YYYY-MM-DD)
        limit: Maximum number of records

    Returns:
        JSON string containing salary slips
    """
    filters = {}
    if employee:
        filters["employee"] = employee
    if start_date:
        filters["start_date"] = [">=", start_date]
    if end_date:
        filters["end_date"] = ["<=", end_date]

    params = {"limit_page_length": limit}
    if filters:
        params["filters"] = json.dumps(filters)

    result = await hr_client.get("/api/resource/Salary Slip", params)
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_salary_slip(salary_slip_id: str) -> str:
    """
    Get details of a specific salary slip.

    Args:
        salary_slip_id: Salary Slip ID

    Returns:
        JSON string containing salary slip details
    """
    result = await hr_client.get(f"/api/resource/Salary Slip/{salary_slip_id}")
    return json.dumps(result, indent=2)


@mcp.tool()
async def list_salary_structures(employee: Optional[str] = None) -> str:
    """
    List salary structures.

    Args:
        employee: Filter by employee ID (optional)

    Returns:
        JSON string containing salary structures
    """
    params = {}
    if employee:
        params["filters"] = json.dumps({"employee": employee})

    result = await hr_client.get("/api/resource/Salary Structure Assignment", params)
    return json.dumps(result, indent=2)


# ============================================================================
# EXPENSE CLAIMS TOOLS
# ============================================================================

@mcp.tool()
async def list_expense_claims(
    employee: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 20
) -> str:
    """
    List expense claims.

    Args:
        employee: Filter by employee ID
        status: Filter by status (Draft/Submitted/Approved/Rejected/Paid)
        limit: Maximum number of records

    Returns:
        JSON string containing expense claims
    """
    filters = {}
    if employee:
        filters["employee"] = employee
    if status:
        filters["approval_status"] = status

    params = {"limit_page_length": limit}
    if filters:
        params["filters"] = json.dumps(filters)

    result = await hr_client.get("/api/resource/Expense Claim", params)
    return json.dumps(result, indent=2)


@mcp.tool()
async def create_expense_claim(
    employee: str,
    expense_date: str,
    expense_type: str,
    amount: float,
    description: str,
    company: str
) -> str:
    """
    Create a new expense claim.

    Args:
        employee: Employee ID
        expense_date: Date of expense (YYYY-MM-DD)
        expense_type: Type of expense
        amount: Claim amount
        description: Description of expense
        company: Company name

    Returns:
        JSON string containing created expense claim
    """
    data = {
        "employee": employee,
        "posting_date": expense_date,
        "company": company,
        "expenses": [
            {
                "expense_date": expense_date,
                "expense_type": expense_type,
                "amount": amount,
                "description": description
            }
        ]
    }

    result = await hr_client.post("/api/resource/Expense Claim", data)
    return json.dumps(result, indent=2)


# ============================================================================
# SHIFT MANAGEMENT TOOLS
# ============================================================================

@mcp.tool()
async def list_shifts() -> str:
    """
    List all shifts.

    Returns:
        JSON string containing list of shifts
    """
    result = await hr_client.get("/api/resource/Shift Type")
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_shift_assignments(
    employee: Optional[str] = None,
    shift_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> str:
    """
    Get shift assignments for employees.

    Args:
        employee: Filter by employee ID
        shift_type: Filter by shift type
        start_date: Filter from date (YYYY-MM-DD)
        end_date: Filter to date (YYYY-MM-DD)

    Returns:
        JSON string containing shift assignments
    """
    filters = {}
    if employee:
        filters["employee"] = employee
    if shift_type:
        filters["shift_type"] = shift_type
    if start_date:
        filters["start_date"] = [">=", start_date]
    if end_date:
        filters["end_date"] = ["<=", end_date]

    params = {}
    if filters:
        params["filters"] = json.dumps(filters)

    result = await hr_client.get("/api/resource/Shift Assignment", params)
    return json.dumps(result, indent=2)


# ============================================================================
# DEPARTMENT AND DESIGNATION TOOLS
# ============================================================================

@mcp.tool()
async def list_departments() -> str:
    """
    List all departments.

    Returns:
        JSON string containing list of departments
    """
    result = await hr_client.get("/api/resource/Department")
    return json.dumps(result, indent=2)


@mcp.tool()
async def list_designations() -> str:
    """
    List all designations.

    Returns:
        JSON string containing list of designations
    """
    result = await hr_client.get("/api/resource/Designation")
    return json.dumps(result, indent=2)


@mcp.tool()
async def list_employment_types() -> str:
    """
    List all employment types.

    Returns:
        JSON string containing list of employment types
    """
    result = await hr_client.get("/api/resource/Employment Type")
    return json.dumps(result, indent=2)


# ============================================================================
# APPRAISAL TOOLS
# ============================================================================

@mcp.tool()
async def list_appraisals(
    employee: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 20
) -> str:
    """
    List employee appraisals.

    Args:
        employee: Filter by employee ID
        status: Filter by status (Draft/Submitted/Completed/Cancelled)
        limit: Maximum number of records

    Returns:
        JSON string containing appraisals
    """
    filters = {}
    if employee:
        filters["employee"] = employee
    if status:
        filters["status"] = status

    params = {"limit_page_length": limit}
    if filters:
        params["filters"] = json.dumps(filters)

    result = await hr_client.get("/api/resource/Appraisal", params)
    return json.dumps(result, indent=2)


# ============================================================================
# TRAINING TOOLS
# ============================================================================

@mcp.tool()
async def list_training_programs() -> str:
    """
    List all training programs.

    Returns:
        JSON string containing training programs
    """
    result = await hr_client.get("/api/resource/Training Program")
    return json.dumps(result, indent=2)


@mcp.tool()
async def list_training_events(
    training_program: Optional[str] = None,
    status: Optional[str] = None
) -> str:
    """
    List training events.

    Args:
        training_program: Filter by training program
        status: Filter by status

    Returns:
        JSON string containing training events
    """
    filters = {}
    if training_program:
        filters["training_program"] = training_program
    if status:
        filters["status"] = status

    params = {}
    if filters:
        params["filters"] = json.dumps(filters)

    result = await hr_client.get("/api/resource/Training Event", params)
    return json.dumps(result, indent=2)


# ============================================================================
# RECRUITMENT TOOLS
# ============================================================================

@mcp.tool()
async def list_job_openings(status: Optional[str] = None) -> str:
    """
    List job openings.

    Args:
        status: Filter by status (Open/Closed)

    Returns:
        JSON string containing job openings
    """
    params = {}
    if status:
        params["filters"] = json.dumps({"status": status})

    result = await hr_client.get("/api/resource/Job Opening", params)
    return json.dumps(result, indent=2)


@mcp.tool()
async def list_job_applicants(
    job_opening: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 20
) -> str:
    """
    List job applicants.

    Args:
        job_opening: Filter by job opening
        status: Filter by status (Open/Replied/Hold/Accepted/Rejected)
        limit: Maximum number of records

    Returns:
        JSON string containing job applicants
    """
    filters = {}
    if job_opening:
        filters["job_title"] = job_opening
    if status:
        filters["status"] = status

    params = {"limit_page_length": limit}
    if filters:
        params["filters"] = json.dumps(filters)

    result = await hr_client.get("/api/resource/Job Applicant", params)
    return json.dumps(result, indent=2)


# ============================================================================
# CUSTOM REPORTS AND ANALYTICS
# ============================================================================

@mcp.tool()
async def get_employee_analytics(employee: str) -> str:
    """
    Get comprehensive analytics for an employee including attendance, leaves, and performance.

    Args:
        employee: Employee ID

    Returns:
        JSON string containing employee analytics
    """
    # Fetch multiple data points
    employee_data = await hr_client.get(f"/api/resource/Employee/{employee}")

    # Get recent attendance
    attendance_params = {
        "filters": json.dumps({"employee": employee}),
        "limit_page_length": 30,
        "order_by": "attendance_date desc"
    }
    attendance_data = await hr_client.get("/api/resource/Attendance", attendance_params)

    # Get leave balance
    leave_balance_params = {"filters": json.dumps({"employee": employee})}
    leave_balance = await hr_client.get("/api/resource/Leave Allocation", leave_balance_params)

    # Get recent leave applications
    leave_apps_params = {
        "filters": json.dumps({"employee": employee}),
        "limit_page_length": 10,
        "order_by": "creation desc"
    }
    leave_applications = await hr_client.get("/api/resource/Leave Application", leave_apps_params)

    analytics = {
        "employee": employee_data,
        "recent_attendance": attendance_data,
        "leave_balance": leave_balance,
        "recent_leave_applications": leave_applications
    }

    return json.dumps(analytics, indent=2)


@mcp.tool()
async def run_custom_report(
    report_name: str,
    filters: Optional[str] = None
) -> str:
    """
    Run a custom Frappe report.

    Args:
        report_name: Name of the report
        filters: JSON string of filters

    Returns:
        JSON string containing report data
    """
    endpoint = f"/api/method/frappe.desk.query_report.run"
    params = {
        "report_name": report_name
    }
    if filters:
        params["filters"] = filters

    result = await hr_client.get(endpoint, params)
    return json.dumps(result, indent=2)


# ============================================================================
# RESOURCES - Document templates and schemas
# ============================================================================

@mcp.resource("employee://schema")
async def get_employee_schema() -> str:
    """Get the Employee doctype schema"""
    result = await hr_client.get("/api/resource/Employee/meta")
    return json.dumps(result, indent=2)


@mcp.resource("leave-application://schema")
async def get_leave_application_schema() -> str:
    """Get the Leave Application doctype schema"""
    result = await hr_client.get("/api/resource/Leave Application/meta")
    return json.dumps(result, indent=2)


@mcp.resource("attendance://schema")
async def get_attendance_schema() -> str:
    """Get the Attendance doctype schema"""
    result = await hr_client.get("/api/resource/Attendance/meta")
    return json.dumps(result, indent=2)


# ============================================================================
# PROMPTS - Common HR tasks
# ============================================================================

@mcp.prompt()
def onboard_employee_prompt() -> str:
    """Prompt for onboarding a new employee"""
    return """I'll help you onboard a new employee. Please provide:
1. Full name
2. First name
3. Last name
4. Gender (Male/Female/Other)
5. Date of birth (YYYY-MM-DD)
6. Date of joining (YYYY-MM-DD)
7. Company
8. Department
9. Designation
10. Employment type
11. Personal email
12. Mobile number

I'll create the employee record and guide you through the complete onboarding process."""


@mcp.prompt()
def process_leave_request_prompt() -> str:
    """Prompt for processing a leave request"""
    return """I'll help you process a leave request. Please provide:
1. Employee ID or name
2. Leave type
3. From date (YYYY-MM-DD)
4. To date (YYYY-MM-DD)
5. Reason for leave
6. Is it a half day? (yes/no)

I'll check the employee's leave balance and create the leave application."""


@mcp.prompt()
def monthly_payroll_prompt() -> str:
    """Prompt for processing monthly payroll"""
    return """I'll help you with monthly payroll processing. Please provide:
1. Month and year (MM-YYYY)
2. Company name
3. Department (optional - leave empty for all departments)

I'll retrieve salary slips and help process payroll for the specified period."""


@mcp.prompt()
def attendance_report_prompt() -> str:
    """Prompt for generating attendance report"""
    return """I'll generate an attendance report. Please provide:
1. Employee ID (optional - leave empty for all employees)
2. From date (YYYY-MM-DD)
3. To date (YYYY-MM-DD)
4. Department (optional)

I'll fetch attendance records and provide a comprehensive report."""


# ============================================================================
# MAIN SERVER ENTRY POINT
# ============================================================================

def main():
    """Run the MCP server"""
    import asyncio

    # Verify configuration
    if not FRAPPE_API_KEY or not FRAPPE_API_SECRET:
        logger.warning("FRAPPE_API_KEY or FRAPPE_API_SECRET not set. Please configure environment variables.")

    logger.info(f"Starting Frappe HR MCP Server for {FRAPPE_URL}")

    # Run the server
    mcp.run()


if __name__ == "__main__":
    main()
