# Frappe HR MCP Server

A comprehensive Model Context Protocol (MCP) server for interacting with Frappe HR instances via LLMs (Claude, ChatGPT, or offline LLMs).

## Overview

This MCP server provides extensive tools and resources for managing all aspects of Frappe HR through AI assistants. It enables natural language interactions with your Frappe HR system for employee management, leave tracking, attendance, payroll, recruitment, and more.

## Features

### Employee Management
- List, create, update, and retrieve employee records
- Access detailed employee information
- Manage employee demographics and work details

### Leave Management
- Create and manage leave applications
- Approve/reject leave requests
- Check leave balances
- Track leave history

### Attendance Tracking
- Mark daily attendance
- View attendance records with filters
- Track attendance patterns
- Support for various attendance statuses (Present, Absent, Half Day, Work From Home)

### Payroll Operations
- View salary slips
- Access salary structures
- Track payroll history

### Shift Management
- List available shifts
- View and manage shift assignments
- Track shift schedules

### Expense Claims
- Create expense claims
- Track expense claim status
- Manage reimbursements

### Recruitment
- List job openings
- Track job applicants
- Manage hiring pipeline

### Training & Development
- View training programs
- Track training events
- Manage employee training records

### Performance Management
- Access employee appraisals
- Track performance reviews

### Analytics & Reporting
- Get comprehensive employee analytics
- Run custom reports
- Access historical data

## Installation & Setup

### Prerequisites

1. Docker and Docker Compose installed
2. Nginx proxy network running (from the nginx directory)
3. Frappe HR instance with API access
4. API credentials from your Frappe HR instance

### Getting API Credentials

1. Log in to your Frappe HR instance: https://shivankittech.frappehr.com
2. Navigate to: User List → Select your user
3. Click on the "API Access" section
4. Click "Generate Keys"
5. Copy the API Key and API Secret

### Configuration

1. Copy the sample environment file:
```bash
cp sample.env .env
```

2. Edit `.env` and configure:
```bash
# Your Frappe HR API credentials
FRAPPE_API_KEY=your_api_key_here
FRAPPE_API_SECRET=your_api_secret_here

# Your email for Let's Encrypt SSL
LETSENCRYPT_EMAIL=your-email@example.com
```

### Deployment

1. Ensure the nginx proxy is running:
```bash
cd ../nginx
docker-compose up -d
cd ../hr-mcp
```

2. Build and start the MCP server:
```bash
docker-compose up --build -d
```

3. Check logs to verify it's running:
```bash
docker-compose logs -f
```

4. The server will be available at: https://hr.mcp.tattva.cloud

## Usage with AI Assistants

### Claude Desktop

Add to your Claude Desktop configuration (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "frappe-hr": {
      "url": "https://hr.mcp.tattva.cloud"
    }
  }
}
```

### Example Prompts

Once configured, you can use natural language with your AI assistant:

**Employee Management:**
- "List all active employees in the IT department"
- "Create a new employee record for John Doe"
- "Show me details for employee EMP-001"

**Leave Management:**
- "Apply for sick leave from 2025-11-15 to 2025-11-17"
- "What's my leave balance?"
- "Approve leave application LA-2025-00123"

**Attendance:**
- "Mark attendance for employee EMP-001 as present for today"
- "Show attendance records for the last 30 days"

**Payroll:**
- "Show salary slip for November 2025"
- "What's my salary structure?"

**Reports:**
- "Generate attendance report for IT department this month"
- "Show me analytics for employee EMP-001"

## Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│   AI Assistant  │ ◄─────► │   MCP Server     │ ◄─────► │   Frappe HR     │
│ (Claude/GPT)    │         │ (hr.mcp.tattva   │         │ (shivankittech  │
│                 │         │  .cloud)         │         │  .frappehr.com) │
└─────────────────┘         └──────────────────┘         └─────────────────┘
                                     │
                                     ▼
                            ┌──────────────────┐
                            │  NGINX Proxy     │
                            │  (Let's Encrypt) │
                            └──────────────────┘
```

## Available Tools

The MCP server provides 40+ tools organized by category:

### Employee Tools
- `list_employees` - List all employees with filters
- `get_employee` - Get employee details
- `create_employee` - Create new employee
- `update_employee` - Update employee information

### Leave Tools
- `list_leave_applications` - List leave applications
- `get_leave_application` - Get leave details
- `create_leave_application` - Apply for leave
- `approve_leave_application` - Approve leave
- `reject_leave_application` - Reject leave
- `get_leave_balance` - Check leave balance

### Attendance Tools
- `list_attendance` - List attendance records
- `mark_attendance` - Mark attendance

### Payroll Tools
- `list_salary_slips` - List salary slips
- `get_salary_slip` - Get salary slip details
- `list_salary_structures` - List salary structures

### Expense Tools
- `list_expense_claims` - List expense claims
- `create_expense_claim` - Create expense claim

### Shift Tools
- `list_shifts` - List all shifts
- `get_shift_assignments` - Get shift assignments

### Organization Tools
- `list_departments` - List departments
- `list_designations` - List designations
- `list_employment_types` - List employment types

### Performance Tools
- `list_appraisals` - List appraisals

### Training Tools
- `list_training_programs` - List training programs
- `list_training_events` - List training events

### Recruitment Tools
- `list_job_openings` - List job openings
- `list_job_applicants` - List job applicants

### Analytics Tools
- `get_employee_analytics` - Get comprehensive employee analytics
- `run_custom_report` - Run custom Frappe reports

## Resources

The server provides schema resources for understanding document structures:
- `employee://schema` - Employee doctype schema
- `leave-application://schema` - Leave Application schema
- `attendance://schema` - Attendance schema

## Prompts

Pre-configured prompts for common workflows:
- `onboard_employee_prompt` - Guide for onboarding new employees
- `process_leave_request_prompt` - Leave request processing
- `monthly_payroll_prompt` - Monthly payroll processing
- `attendance_report_prompt` - Attendance reporting

## API Authentication

The server uses Token-based authentication with Frappe HR:
- Authentication header: `Authorization: token {api_key}:{api_secret}`
- All requests are made over HTTPS
- Credentials are stored securely in environment variables

## Security Considerations

1. **API Credentials**: Never commit `.env` file to version control
2. **HTTPS Only**: All communication uses SSL/TLS via Let's Encrypt
3. **Network Isolation**: Server runs in isolated Docker network
4. **Non-root User**: Container runs as non-root user for security
5. **Rate Limiting**: Consider implementing rate limiting for production use

## Troubleshooting

### Server not starting
```bash
# Check logs
docker-compose logs hr-mcp

# Verify environment variables
docker-compose config

# Test Frappe HR connectivity
docker-compose exec hr-mcp python -c "import httpx; print(httpx.get('https://shivankittech.frappehr.com/api/method/ping'))"
```

### Authentication errors
- Verify API Key and API Secret in `.env`
- Ensure user has proper permissions in Frappe HR
- Check if API Access is enabled for the user

### Network connectivity issues
- Ensure nginx proxy network is running: `docker network ls | grep nginx_proxy`
- Verify DNS resolves: `dig hr.mcp.tattva.cloud`
- Check firewall rules allow traffic on port 443

## Maintenance

### Viewing Logs
```bash
docker-compose logs -f hr-mcp
```

### Restarting Server
```bash
docker-compose restart
```

### Updating Server
```bash
docker-compose down
docker-compose up --build -d
```

### Backup Configuration
```bash
# Backup environment file
cp .env .env.backup
```

## Development

### Running Locally (without Docker)

1. Install Python 3.11+
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set environment variables:
```bash
export FRAPPE_URL=https://shivankittech.frappehr.com
export FRAPPE_API_KEY=your_key
export FRAPPE_API_SECRET=your_secret
```

4. Run the server:
```bash
python server.py
```

### Adding New Tools

1. Edit `server.py`
2. Add new tool function with `@mcp.tool()` decorator
3. Follow existing patterns for error handling
4. Update documentation
5. Rebuild container

## Performance Optimization

- Server uses async/await for non-blocking I/O
- HTTP connection pooling via httpx
- Response caching can be added for frequently accessed data
- Consider deploying multiple instances behind load balancer for high traffic

## Contributing

When contributing:
1. Follow existing code style
2. Add docstrings for all functions
3. Update README for new features
4. Test thoroughly with actual Frappe HR instance

## License

See LICENSE file in repository root.

## Support

For issues related to:
- **Frappe HR**: Visit https://discuss.frappe.io
- **MCP Protocol**: Visit https://github.com/modelcontextprotocol
- **This Server**: Create issue in repository

## Resources

- [Frappe HR Documentation](https://docs.frappe.io/hr)
- [Frappe REST API](https://docs.frappe.io/framework/user/en/api/rest)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

## Version

Current Version: 1.0.0

## Changelog

### 1.0.0 (2025-11-09)
- Initial release
- 40+ tools for comprehensive HR management
- Support for all major Frappe HR modules
- Docker deployment with nginx proxy integration
- SSL/TLS support via Let's Encrypt
- Comprehensive documentation

---

Built with ❤️ for seamless AI-powered HR management
