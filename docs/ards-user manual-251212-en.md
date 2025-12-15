# ARDS User Manual  

**System Name**: Automated Reporting & Distribution System (Self‑Service Reporting Data Distribution System)  

---

## Table of Contents  

1. [System Introduction](#1-system-introduction)  
2. [User Roles and Permissions](#2-user-roles-and-permissions)  
3. [System Login](#3-system-login)  
4. [Dashboard](#4-dashboard)  
5. [Data Source Management](#5-data-source-management)  
6. [SQL Script Management](#6-sql-script-management)  
7. [Report Task Management](#7-report-task-management)  
8. [Approval Center](#8-approval-center)  
9. [Execution History](#9-execution-history)  
10. [Mail Management](#10-mail-management)  
11. [User Management](#11-user-management)  
12. [System Settings](#12-system-settings)  
13. [FAQ](#13-faq)  

---

## 1. System Introduction  

### 1.1 System Overview  

ARDS (Automated Reporting & Distribution System) is an enterprise‑level self‑service reporting platform for IT departments, designed to automate report export and email distribution.  

**Core Features**:  
- Multi‑data‑source management: supports MySQL, PostgreSQL, Oracle, SQL Server  
- SQL script version control: parameterized queries, dynamic date variables  
- Automated task scheduling: flexible Cron‑expression configuration, supports natural‑language description  
- Approval workflow: submit‑approve mechanism for scripts and tasks  
- Email distribution: recipient groups, mail templates, attachment compression/encryption  
- Execution monitoring: complete execution history, failure retry, file download  

**Applicable Scenarios**:  
- Automated generation of daily, weekly, monthly, quarterly, and annual reports  
- Scheduled data report delivery to business units, finance, compliance, etc.  
- Reduce manual operations and improve report‑generation efficiency  

### 1.2 System Architecture  

```
User → Frontend Interface → Backend API → Database Query → Excel/CSV Generation → Email Delivery
            ↓
         Task Scheduler (Scheduled Execution)
```

### 1.3 Security Features  

- **User Passwords**: Bcrypt hash encryption  
- **Database Credentials**: AES‑256‑GCM encrypted storage  
- **API Authentication**: JWT tokens, 60‑minute expiration  
- **SQL Protection**: Blacklist + whitelist validation, only SELECT queries allowed  
- **Report Files**: Supports ZIP compression and password encryption  
- **Audit Logs**: Complete operation records  

---

## 2. User Roles and Permissions  

### 2.1 Role Description  

ARDS adopts Role‑Based Access Control (RBAC) with four predefined roles:  

| Role         | Chinese Name  | Scope                                                        | Typical Users                             |
| ------------ | ------------- | ------------------------------------------------------------ | ----------------------------------------- |
| **Admin**    | Administrator | Full system access, including user management and system settings | IT Administrators, System Owners          |
| **Reviewer** | Approver      | Approve scripts and tasks, execute tasks, view all records   | Business Supervisors, Department Managers |
| **Operator** | Operator      | Create and manage data sources, scripts, tasks, submit for approval | Report Developers, Business Analysts      |
| **Executor** | Executor      | View tasks, manually execute tasks, view execution history   | General Users, Report Consumers           |

### 2.2 Role‑Permission Matrix  

| Feature Module             | Admin                  | Reviewer                | Operator | Executor                |
| -------------------------- | ---------------------- | ----------------------- | -------- | ----------------------- |
| **Dashboard**              | ✓                      | ✓                       | ✓        | ✓                       |
| **Data Source Management** | ✓                      | –                       | ✓        | –                       |
| – New Data Source          | ✓                      | –                       | ✓        | –                       |
| – Edit Data Source         | ✓                      | –                       | ✓        | –                       |
| – Test Connection          | ✓                      | –                       | ✓        | –                       |
| **SQL Script Management**  | ✓                      | ✓ (View/Test)           | ✓        | –                       |
| – New Script               | ✓                      | –                       | ✓        | –                       |
| – Edit Script              | ✓                      | –                       | ✓        | –                       |
| – Test Execution           | ✓                      | ✓                       | ✓        | –                       |
| – Submit for Approval      | ✓                      | –                       | ✓        | –                       |
| **Report Task Management** | ✓                      | ✓ (Read‑Only + Execute) | ✓        | ✓ (Read‑Only + Execute) |
| – New Task                 | ✓                      | –                       | ✓        | –                       |
| – Edit Task                | ✓                      | –                       | ✓        | –                       |
| – Submit for Approval      | ✓                      | –                       | ✓        | –                       |
| – Manual Execution         | ✓                      | ✓                       | ✓        | ✓                       |
| **Approval Center**        | ✓                      | ✓                       | –        | –                       |
| – Approve Scripts          | ✓                      | ✓                       | –        | –                       |
| – Approve Tasks            | ✓                      | ✓                       | –        | –                       |
| **Execution History**      | ✓                      | ✓                       | ✓        | ✓                       |
| – View Records             | ✓                      | ✓                       | ✓        | ✓                       |
| – Download Reports         | ✓                      | ✓                       | ✓        | ✓                       |
| – Retry Execution          | ✓                      | ✓                       | ✓        | ✓                       |
| **Mail Management**        | ✓                      | –                       | ✓        | –                       |
| – Recipient Management     | ✓                      | –                       | ✓        | –                       |
| – Recipient Groups         | ✓                      | –                       | ✓        | –                       |
| – Sender Configuration     | ✓ (Create/Edit/Delete) | ✓ (View)                | ✓ (View) | ✓ (View)                |
| – Mail Templates           | ✓                      | –                       | ✓        | –                       |
| **User Management**        | ✓                      | –                       | –        | –                       |
| **System Settings**        | ✓                      | –                       | –        | –                       |

**Permission Inheritance**:  
- Admin > Reviewer > Operator > Executor  
- Higher‑level roles possess all permissions of lower‑level roles  

---

## 3. System Login  

### 3.1 Login Steps  

1. Open a browser and navigate to the system address (e.g., `http://your‑server:3000`)  
2. The login page displays the title “Automated Reporting & Distribution System”  
3. Enter username and password  
4. Click the **Login** button  

![Login Page](../docs/sc/login‑page.png)  

### 3.2 Login Requirements  

- **Username**: Created by system administrator, at least 3 characters  
- **Password**: At least 6 characters  
- **Session Timeout**: 60 minutes after login; timeout requires re‑login  

### 3.3 First Login  

After the first login, it is recommended to:  
1. Familiarize yourself with the left‑navigation menu  
2. Check the dashboard for a system overview  
3. Explore accessible features based on your role permissions  

### 3.4 Logout  

Click the username in the top‑right corner → **Logout**  

---

## 4. Dashboard  

### 4.1 Overview  

The dashboard is the homepage after login, providing an overview of the system’s overall operation.  

### 4.2 Statistic Cards  

The top of the page displays four core metrics:  

| Metric                    | Description                                 | Icon Color |
| ------------------------- | ------------------------------------------- | ---------- |
| **Data Sources**          | Number of configured database connections   | Blue       |
| **SQL Scripts**           | Total number of created SQL scripts         | Green      |
| **Report Tasks**          | Total number of configured report tasks     | Orange     |
| **Successful Executions** | Number of recent successful task executions | Green      |

### 4.3 Recent Execution Records  

Shows the latest 10 task‑execution records, including:  
- Task Name (click to view details)  
- Execution Status (Pending/Running/Success/Failed)  
- Start Time  
- Completion Time  
- Duration (seconds)  

Click **View All** to jump to the [Execution History] page.  

---

## 5. Data Source Management  

### 5.1 Description  

Data Source Management maintains database‑connection information within the system. ARDS supports the following database types:  
- MySQL  
- PostgreSQL  
- Oracle  
- SQL Server  

**Important**: For security, it is recommended to configure **read‑only accounts** only.  

### 5.2 Data Source List  

Path: Left Menu → Development Management → Data Source Management  

**List Fields**:  
- Data Source Name  
- Database Type  
- Host:Port  
- Database Name  
- Connection Status (Available / Unavailable)  
- Status (Enabled/Disabled)  
- Creation Time  

**Action Buttons**:  
- Edit: Modify data‑source configuration  
- Delete: Delete data source (requires confirmation)  

### 5.3 New Data Source  

#### 5.3.1 Creation Steps  

1. Click the **New Data Source** button in the top‑right corner  
2. Fill in basic information:  
   - **Data Source Name**: Descriptive name (required)  
   - **Database Type**: Select MySQL/PostgreSQL/Oracle/SQL Server (required)  
   - **Description**: Brief explanation (optional)  
3. Fill in connection information:  
   - **Host**: Database server IP or domain (e.g., 192.168.1.100)  
   - **Port**: Database port number (default: MySQL 3306, PostgreSQL 5432)  
   - **Database Name**: Target database name  
   - **Username**: Database username (recommend read‑only account)  
   - **Password**: Database password (stored encrypted)  
4. Select status: Enabled/Disabled  
5. Click **Test Connection** to verify configuration  
6. After successful test, click **Save**  

#### 5.3.2 Test Connection  

The system attempts to connect to the database and execute a simple query:  
- **Success**: Displays “Connection test successful”; you may save  
- **Failure**: Displays error message (e.g., incorrect credentials, network issue); please check configuration  

### 5.4 Edit Data Source  

1. Click the **Edit** button in the list  
2. Modify the necessary fields  
3. **Password field**: If left blank, the original password is not changed  
4. After modification, it is recommended to **Test Connection** again  
5. Click **Save**  

### 5.5 Delete Data Source  

**Note**:  
- If a data source is referenced by SQL scripts, disassociate it before deletion  
- Deletion is irreversible; please proceed with caution  

---

## 6. SQL Script Management  

### 6.1 Description  

SQL scripts are the core of report tasks, defining the logic for querying data from databases.  

**Core Features**:  
- **Parameterized Queries**: Support custom parameters (e.g., date ranges)  
- **Dynamic Date Variables**: System automatically replaces `${today}`, `${month_begin}`, etc.  
- **Version Control**: Modifications generate new versions; old versions are traceable  
- **Test Execution**: SQL can be tested online before saving  
- **Category Management**: Categorize by report period (daily/weekly/monthly, etc.) and target department  

### 6.2 Script List  

Path: Left Menu → Development Management → SQL Scripts  

**Filter Options**:  
- Script Name (fuzzy search)  
- Status (Enabled/Disabled)  

**List Fields**:  
- Script Name  
- Data Source  
- Parameter Count  
- Status  
- Creation Time  

### 6.3 New Script  

#### 6.3.1 Basic Information  

- **Script Name**: Unique identifier; recommended naming convention (e.g., `daily_sales_report`)  
- **Data Source**: Select a configured data source  
- **Description**: Script purpose  
- **Report Period**: Select report type  
  - Daily (DAILY)  
  - Weekly (WEEKLY)  
  - Semi‑Monthly (SEMI_MONTHLY)  
  - Monthly (MONTHLY)  
  - Quarterly (QUARTERLY)  
  - Annual (ANNUAL)  
  - Other (OTHER)  
- **Target Department**: Select target department  
  - Business Department (BUSINESS)  
  - Finance Department (FINANCE)  
  - Compliance Department (COMPLIANCE)  
  - Risk Department (RISK)  
  - Internal Audit (INTERNAL_AUDIT)  
  - Other (OTHER)  

#### 6.3.2 SQL Editor  

**Editor Features**:  
- Syntax highlighting  
- Code hints  
- Multi‑line editing  
- Shortcut support (Ctrl+S to save)  

**SQL Security Rules**:  

The system automatically validates SQL statements to ensure security:  

✅ **Allowed Operations**:  
- SELECT queries  
- WITH (CTE) common table expressions  

❌ **Prohibited Operations**:  
- Data modification: UPDATE, DELETE, INSERT  
- Schema changes: DROP, TRUNCATE, ALTER, CREATE  
- Privilege operations: GRANT, REVOKE  
- Stored procedures: EXEC, EXECUTE, CALL  
- Multi‑statement execution (semicolon‑separated)  

**Automatic Row Limit**:  
- The system automatically appends a LIMIT/TOP clause (default 50,000 rows)  
- Prevents system slowdown due to oversized result sets  

#### 6.3.3 Dynamic Date Variables  

The following system variables can be used in SQL; they are automatically replaced with actual dates during execution:  

| Variable              | Description                   | Example Value (assuming today is 2025‑12‑12) |
| --------------------- | ----------------------------- | -------------------------------------------- |
| `${today}`            | Current date                  | 2025‑12‑12                                   |
| `${yesterday}`        | Previous day                  | 2025‑12‑11                                   |
| `${month_begin}`      | First day of current month    | 2025‑12‑01                                   |
| `${month_end}`        | Last day of current month     | 2025‑12‑31                                   |
| `${last_month_begin}` | First day of previous month   | 2025‑11‑01                                   |
| `${last_month_end}`   | Last day of previous month    | 2025‑11‑30                                   |
| `${yyyyMMdd}`         | Current date (compact format) | 20251212                                     |

**Usage Example**:  

```sql
-- Query yesterday's order data
SELECT order_id, customer_name, amount, order_date
FROM orders
WHERE order_date = '${yesterday}'

-- Query monthly sales summary
SELECT
    product_category,
    SUM(amount) AS total_sales
FROM sales
WHERE sale_date BETWEEN '${month_begin}' AND '${month_end}'
GROUP BY product_category
```

#### 6.3.4 Custom Parameters  

Besides system date variables, you can configure custom parameters:  

1. Click the **Add Parameter** button  
2. Configure parameter properties:  
   - **Parameter Name**: Unique identifier (e.g., `start_date`)  
   - **Type**: String/Number/Date/DateTime/Boolean  
   - **Default Value**: Optional  
   - **Required**: Yes/No  
   - **Description**: Parameter explanation  

3. Use in SQL: `${parameter_name}`  

**Parameter Usage Example**:  

```sql
-- Custom parameter: department (string type, required)
SELECT employee_id, employee_name, department
FROM employees
WHERE department = '${department}'
  AND hire_date >= '${month_begin}'
```

When executing the task, the system prompts for the value of `department`.  

### 6.4 Test Execution  

Before saving the script, it is strongly recommended to test the SQL statement:  

1. Click the **Test Execution** button  
2. In the pop‑up window, observe:  
   - **System Parameters**: Automatically calculated date variables (can be manually adjusted)  
   - **Custom Parameters**: Values to be filled  
3. Switch to the **Parameter Configuration** tab and fill in parameter values  
4. Click the **Execute** button  
5. View execution results:  
   - Returned row count  
   - Data table preview  
   - Error messages (if any)  

**After successful testing, click **Save** to create the script.**  

### 6.5 Edit Script  

1. Click the **Edit** button in the list  
2. Modify script content  
3. Test execution again  
4. Click **Save**  

**Version Control**:  
- Each save generates a new version  
- Old versions remain in history  
- Tasks reference a specific version; modifying a script does not affect already‑running tasks  
- Version statuses: Draft (DRAFT), Pending Review (PENDING_REVIEW), Approved (APPROVED), Rejected (REJECTED), Disabled (DISABLED)  

### 6.6 Delete Script  

**Note**:  
- If a script is referenced by tasks, deactivate those tasks before deletion  
- Deletion is irreversible  

---

## 7. Report Task Management  

### 7.1 Description  

Report tasks are the core functionality of ARDS, used to configure automated report generation and distribution.  

**Task Lifecycle**:  
```
Create → Pending Approval → Approved/Rejected → Active ↔ Inactive/Rejected
                                                          ↓
                                              Pending Delete (Admin confirmation)
```

**Important Notes**:  
- After creation, a task immediately enters **Pending Approval** status; no separate submission is required  
- Activating a task only sets `is_active=True`; `status` is not changed  
- Deactivating a task sets `is_active=False` and changes `status` to `INACTIVE`  
- Rejected tasks can be edited and resubmitted for approval  
- An Operator’s delete request changes the task status to **Pending Delete** (`PENDING_DELETE`), requiring Admin confirmation  

**Main Features**:  
- Scheduled execution  
- Automatic Excel/CSV report generation  
- Automatic email delivery  
- Execution result monitoring  

### 7.2 Task List  

Path: Left Menu → Development Management → Report Tasks (Operator/Admin)  
or: Left Menu → Task Execution (Executor)  

**Filter Options**:  
- Task Name (fuzzy search)  
- Status (Pending Approval/Active/Inactive/Rejected/Pending Delete)  
- Report Period  
- Target Department  

**List Fields**:  
- Task Name  
- Script Name  
- Schedule Setting (e.g., Daily 08:00, Weekly Monday 10:00)  
- Export Format (Excel/CSV)  
- Status  
- Last Execution (time and status)  
- Next Execution Time  

**Statistics**:  
The top of the page displays task statistics:  
- Total Tasks  
- Active  
- Pending Approval  
- Recent Failures  

### 7.3 New Task  

#### 7.3.1 Creation Process Overview  

Creating a new task involves four steps:  
1. **Basic Information**: Task name and script selection  
2. **Schedule Configuration**: Execution time and frequency  
3. **Export Configuration**: Mail and file format  
4. **Parameter Configuration**: Script parameter settings  

#### 7.3.2 Step 1: Basic Information  

**Required Fields**:  
- **Task Name**: Unique identifier (e.g., `daily_sales_report_task`)  
- **Select Script**: Choose from the list of approved scripts  

**Optional Fields**:  
- **Task Description**: Purpose of the task  

**Script Filtering**:  
- Scripts can be filtered by “Report Period” and “Target Department”  
- Only enabled scripts are shown  

Click **Next** to continue.  

#### 7.3.3 Step 2: Schedule Configuration  

**Schedule Types**:  

| Type                | Description                              | Typical Use            |
| ------------------- | ---------------------------------------- | ---------------------- |
| **One‑Time**        | Executes once, no repetition             | Ad‑hoc reports         |
| **Daily**           | Executes daily at fixed time(s)          | Daily reports          |
| **Weekly**          | Executes on specific day(s) of the week  | Weekly reports         |
| **Monthly**         | Executes on specific day(s) of the month | Monthly reports        |
| **Cron Expression** | Custom complex schedule                  | Flexible configuration |

**Daily Schedule Example**:  
- Select “Daily”  
- Click **Add Time**, select execution time (e.g., 08:00)  
- Multiple time points can be added (up to 5)  
- Example: Execute at 8 AM and 8 PM every day  

**Weekly Schedule Example**:  
- Select “Weekly”  
- Select day(s) (multiple selection supported: Monday, Wednesday, Friday)  
- Select execution time (e.g., 10:00)  

**Monthly Schedule Example**:  
- Select “Monthly”  
- Enter day(s) (1‑31, multiple days comma‑separated: 1,15 means 1st and 15th of each month)  
- Select execution time  

**Cron Expression**:  
- For advanced users  
- Format: `minute hour day month day‑of‑week`  
- Examples:  
  - `0 8 * * *`: Every day at 08:00  
  - `0 10 * * 1`: Every Monday at 10:00  
  - `0 9 1 * *`: 1st day of every month at 09:00  

**Natural Language Parsing** (experimental):  
1. Enter a description in the **Natural Language Description** box, e.g.:  
   - “Every day at 8 AM and 8 PM”  
   - “Every Monday at 10 AM”  
   - “1st and 15th of every month at 9 AM”  
2. Click **Parse**  
3. The system automatically generates the corresponding schedule configuration  

**Cron Expression Preview**:  
- The generated Cron expression is displayed in real‑time  
- A schedule description (in Chinese) is shown  
- The next 5 execution times are displayed  

Click **Next** to continue.  

#### 7.3.4 Step 3: Export Configuration  

**Export Format**:  
- Excel (.xlsx): Recommended, supports formatting  
- CSV (.csv): Suitable for large data volumes  

**Mail Configuration**:  

1. **Sender** (required):  
   - Select a configured sender account  
   - Sender email and SMTP configuration are displayed  

2. **To Groups (To)** (required):  
   - Select one or more recipient groups  
   - Only groups with “Default Purpose” set to **To** or **Both** are shown  
   - Members are automatically merged and deduplicated  

3. **Cc Groups (Cc)** (optional):  
   - Select one or more recipient groups  
   - Only groups with “Default Purpose” set to **Cc** or **Both** are shown  

4. **Additional Recipients** (optional):  
   - Enter additional email addresses, separated by commas  
   - Example: `user1@example.com, user2@example.com`  

5. **Additional Cc** (optional):  
   - Enter additional Cc email addresses  

6. **Mail Template** (optional):  
   - Select a configured mail template  
   - Template includes subject and body  

7. **Mail Subject** (optional):  
   - If filled, overrides the template subject  
   - Supports `${}` variable substitution: `${task_name}`, `${execution_time}`, etc.  

8. **Mail Body** (optional):  
   - Currently uses a fixed‑format HTML template  
   - The `body_template` field does not take effect  

**Automatic Deduplication Note**:  
All To and Cc addresses are automatically merged and deduplicated to avoid duplicate delivery.  

Click **Next** to continue.  

#### 7.3.5 Step 4: Parameter Configuration  

If the selected script contains custom parameters, configure their values in this step:  
- Parameter Name  
- Parameter Type  
- Required  
- Default Value (if any)  

**Example**:  
- `department` (string): Enter “Sales Department”  
- `threshold` (number): Enter “10000”  

If the script has no parameters, this step shows “This script has no parameters configured.”  

Click **Create Task** to finish.  

### 7.4 Task Approval Workflow  

#### 7.4.1 Status Description  

| Status               | Description                                              | Allowed Actions           |
| -------------------- | -------------------------------------------------------- | ------------------------- |
| **Pending Approval** | Created task awaiting Reviewer approval                  | None (awaiting approval)  |
| **Rejected**         | Approval rejected                                        | Edit and resubmit         |
| **Active**           | Approved, task runs normally                             | Execute, Edit, Deactivate |
| **Inactive**         | Task paused, no automatic execution                      | Reactivate, Delete        |
| **Pending Delete**   | Operator requested deletion, awaiting Admin confirmation | Admin confirms deletion   |

**Notes**:  
- After creation, a task immediately enters **Pending Approval** (`PENDING_APPROVAL`); no separate submission is required  
- Activating a task only sets `is_active=True`; `status` is not changed  
- Deactivating a task sets `is_active=False` and changes `status` to `INACTIVE`  

#### 7.4.2 Task Creation and Approval (Operator)  

1. After creating a task, its status is automatically **Pending Approval** (no separate submission needed)  
2. Wait for Reviewer approval  

**Note**:  
- Double‑check configuration before creation  
- After creation, the task enters the approval process; you can only wait for the result  
- **Important**: When an Operator edits an **Active** task, the task status is automatically reset to **Pending Approval** and requires Reviewer re‑approval. Admin edits do **not** reset the status.  

#### 7.4.3 Approve Task (Reviewer)  

Path: Left Menu → Approval Center → Task Approval  

**Approval Page Displays**:  
- Task Name  
- Script Name  
- Schedule Type  
- Submitter  
- Submission Time  

**Approval Actions**:  

1. **Approve**:  
   - Click **Approve** button  
   - Enter approval remarks (optional)  
   - Confirm; task status changes to **Active** and begins automatic execution  

2. **Reject**:  
   - Click **Reject** button  
   - Enter rejection reason (required)  
   - Confirm; task status changes to **Rejected**  
   - Operator must modify and resubmit  

**Approval Rules**:  
- Cannot approve tasks submitted by yourself  
- The script version referenced by the task must be approved  
- Approval records are logged in the audit log  

#### 7.4.4 Activate and Deactivate  

**Activate** (Operator/Admin):  
- For tasks in **Rejected** or **Inactive** status  
- Click **Activate** button  
- Task resumes execution (only sets `is_active=True`, `status` unchanged)  

**Deactivate** (Operator/Admin):  
- For tasks in **Active** status  
- Click **Deactivate** button  
- Task pauses execution (but is not deleted)  
- System sets `is_active=False` and changes `status` to `INACTIVE`  

### 7.5 Manual Execution  

On the task detail page or list, click the **Execute** button to trigger immediate task execution.  

**Execution Requirements**:  
- Task status must be **Active**  
- User role must be Executor or higher  
- Script version must be approved  

**Execution Result**:  
- System returns an execution ID  
- Progress and result can be viewed in [Execution History]  

---

## 8. Approval Center  

### 8.1 Description  

The Approval Center is exclusive to Reviewer and Admin roles, used to approve pending script and task submissions.  

**Approval Objects**:  
- SQL script versions  
- Report tasks  

**Purpose**:  
- Ensure SQL statements are secure and compliant  
- Verify task‑configuration合理性  
- Prevent misoperations affecting the production environment  

### 8.2 Script Approval  

Path: Left Menu → Approval Center → Script Approval  

**Pending Approval List**:  
- Script Name  
- Version Number  
- Change Description  
- Submitter  
- Submission Time  

**Approval Actions**:  

1. **View Details**:  
   - Click **View Details** to examine script content  
   - Compare differences between old and new versions  

2. **Approve**:  
   - Click **Approve** button  
   - Enter approval remarks (optional)  
   - Confirm; script‑version status changes to **Approved**, available for tasks  

3. **Reject**:  
   - Click **Reject** button  
   - Enter rejection reason (required)  
   - Operator must modify and resubmit  

### 8.3 Task Approval  

Path: Left Menu → Approval Center → Task Approval  

Refer to [7.4.3 Approve Task (Reviewer)](#743-approve-task-reviewer).  

### 8.4 Approval Principles  

Suggested focus points during approval:  

**Script Approval**:  
- Does SQL comply with standards (SELECT only)?  
- Any performance issues (e.g., full‑table scans, missing indexes)?  
- Are parameters reasonable?  
- Any data‑leakage risks?  

**Task Approval**:  
- Is schedule reasonable (avoid peak hours)?  
- Are recipients correct?  
- Is mail content appropriate?  
- Could it generate excessive data (affecting system performance)?  

---

## 9. Execution History  

### 9.1 Description  

Execution History records all task‑execution details, used for monitoring task status and troubleshooting.  

Path: Left Menu → Execution History  

### 9.2 Execution Record List  

**Filter Options**:  
- Status (Pending/Running/Success/Failed/Cancelled)  

**List Fields**:  
- Execution ID: Unique identifier  
- Task Name: Click to view details  
- Status: Color‑coded labels  
  - Success: Green  
  - Failed: Red  
  - Running: Blue  
  - Pending: Orange  
- Start Time: When execution began  
- Completion Time: When execution finished  
- Duration (seconds): Total execution time  
- Affected Rows: Number of rows returned  

**Action Buttons**:  
- Details: View execution details  
- Cancel: Cancel a running task  
- Retry: Retry a failed task  

### 9.3 Execution Details  

Click the task name or **Details** button to enter the execution detail page.  

**Execution Information**:  
- Execution ID  
- Task Name  
- Status  
- Start Time  
- Completion Time  
- Duration  
- Affected Rows  

**Execution Log**:  
- Displays detailed execution logs  
- Includes SQL query, data generation, email delivery steps  
- If failed, shows error message  

**Output Files**:  
- Shows generated report file name  
- Click **Download Report** to download Excel/CSV file  

**Re‑execute (Retry)**:  
- If a task fails, click **Retry**  
- **Note**: The current retry function only logs a retry request; it does **not** actually re‑execute the task  
- To re‑execute, use the task’s **Manual Execution** function  

### 9.4 Troubleshooting Failed Tasks  

If a task execution fails, follow these steps:  

1. **Check Execution Log**:  
   - Locate specific error message  
   - Common errors:  
     - Database connection failure  
     - SQL syntax error  
     - Timeout  
     - Mail‑delivery failure  

2. **Check Data Source**:  
   - Is database connection normal?  
   - Are credentials correct?  
   - Is network reachable?  

3. **Check SQL Script**:  
   - Is SQL statement correct?  
   - Are parameters filled?  
   - Is data volume too large?  

4. **Check Mail Configuration**:  
   - Are SMTP settings correct?  
   - Are recipient emails valid?  

5. **Re‑execute**:  
   - After fixing the issue, use the task’s **Manual Execution** function to rerun  
   - Note: The **Retry** button only logs a retry request; it does not actually re‑execute  

---

## 10. Mail Management  

### 10.1 Overview  

The Mail Management module maintains report‑mail recipients, recipient groups, senders, and mail templates.  

Path: Left Menu → Mail Management  

### 10.2 Recipient Management  

#### 10.2.1 Recipient List  

Path: Mail Management → Recipient List  

**List Fields**:  
- Name  
- Email  
- Department  
- Status (Enabled/Disabled)  
- Creation Time  

**Filters**:  
- Name (fuzzy search)  
- Status  

#### 10.2.2 New Recipient  

1. Click **New Recipient** button  
2. Fill in information:  
   - **Name**: Recipient’s name (required)  
   - **Email**: Email address (required, format validated)  
   - **Department**: Department (optional)  
   - **Status**: Enabled/Disabled  
3. Click **Save**  

#### 10.2.3 Edit/Delete Recipient  

- Edit: Click **Edit**, modify information, then save  
- Delete: Click **Delete**, confirm to delete  

**Note**: If a recipient is referenced by a recipient group, remove them from the group first.  

### 10.3 Recipient Groups  

#### 10.3.1 Description  

Recipient groups manage recipients in batches; when configuring tasks, you can select a group instead of adding individuals one‑by‑one.  

**Default Recipient Type**:  
- **To**: As primary recipient  
- **Cc**: As carbon‑copy  
- **Both**: Can be used for To or Cc  

#### 10.3.2 New Recipient Group  

1. Click **New Group** button  
2. Fill in information:  
   - **Group Name**: Name of the group (required)  
   - **Description**: Group explanation (optional)  
   - **Default Recipient Type**: To / Cc / Both  
   - **Members**: Select from recipient list (multiple selection supported)  
3. Click **Save**  

**Usage Example**:  
- “Finance_To”: Default purpose **To**, members are all finance personnel  
- “Management_Cc”: Default purpose **Cc**, members are company management  
- “All_Staff_Both”: Default purpose **Both**, members are all employees  

#### 10.3.3 Edit Recipient Group  

1. Click **Edit** button  
2. Modify group name, description, members  
3. Click **Save**  

### 10.4 Sender Management  

#### 10.4.1 Description  

Sender Management configures email accounts and SMTP server information used for sending reports.  

Path: Mail Management → Senders  

**Permission Notes**:  
- View sender list: All authenticated users  
- Create/Edit/Delete senders: Admin role only  

#### 10.4.2 New Sender  

**Permission Required**: Only Admin role can create, edit, and delete sender configurations.  

1. Click **New Sender** button  
2. Fill in information:  
   - **Name**: Descriptive name (e.g., Default Sender)  
   - **Sender Email**: Sender email address (required)  
   - **Display Name**: Name shown to recipients (e.g., Automated Reporting System)  
   - **Reply‑To**: Reply address (optional)  
   - **SMTP Host**: SMTP server address (e.g., smtp.gmail.com)  
   - **SMTP Port**: Port number (e.g., 587)  
   - **SMTP Username**: SMTP account  
   - **SMTP Password**: SMTP password (stored encrypted)  
   - **Enable TLS**: Whether to use TLS encryption (recommended)  
   - **Enabled**: Whether this sender is enabled  
   - **Set as Default Sender**: Whether to set as system default  
   - **Remarks**: Explanatory notes  
3. Click **Save**  

#### 10.4.3 Test Sender  

1. In the sender list, click **Test** button  
2. Enter a test recipient email  
3. Click **Send Test Email**  
4. Check if email is received  

**Common SMTP Configurations**:  

| Email Provider | SMTP Host             | Port | TLS  |
| -------------- | --------------------- | ---- | ---- |
| Gmail          | smtp.gmail.com        | 587  | Yes  |
| Outlook        | smtp‑mail.outlook.com | 587  | Yes  |
| QQ Mail        | smtp.qq.com           | 587  | Yes  |
| 163 Mail       | smtp.163.com          | 465  | Yes  |

**Note**:  
- Gmail and similar services may require enabling “Less secure app access” or using an “App‑specific password”  
- For corporate email, contact IT department for SMTP configuration  

### 10.5 Mail Templates  

#### 10.5.1 Description  

Mail templates pre‑define email subjects and bodies, supporting HTML format and variable substitution.  

Path: Mail Management → Mail Templates  

#### 10.5.2 New Mail Template  

1. Click **New Template** button  
2. Fill in information:  
   - **Template Name**: Descriptive name (required)  
   - **Description**: Template explanation (optional)  
   - **Subject Template**: Email subject (required)  
   - **Body Template**: Email body, supports HTML (required)  
   - **Compress Attachment (ZIP)**: Whether to compress reports into ZIP  
   - **Encrypt Attachment**: Whether to password‑protect attachments  
   - **Attachment Password**: ZIP password (optional)  
   - **Password Hint**: Hint displayed in email (e.g., “Password: company name + current month”)  
   - **Status**: Enabled/Disabled  
3. Click **Save**  

#### 10.5.3 Template Variables  

**Subject Template** supports the following variables, automatically replaced during sending (using `${}` syntax):  

| Variable            | Description               | Example Value               |
| ------------------- | ------------------------- | --------------------------- |
| `${task_name}`      | Task Name                 | daily_sales_report_task     |
| `${execution_time}` | Execution Time            | 2025‑12‑12 08:00:00         |
| `${row_count}`      | Data Row Count            | 1234                        |
| `${status}`         | Execution Status          | Success                     |
| `${error_message}`  | Error Message (if failed) | Database connection timeout |

**Template Example**:  

**Subject**:  
```
【Report Notification】${task_name} – ${execution_time}
```

**Body**:  
- The system currently uses a fixed‑format HTML template  
- The `body_template` field does **not** take effect; mail content follows a fixed system format  
- The email body automatically includes task name, execution time, row count, etc.  

**Attachment Encryption Example**:  
- Check **Compress Attachment (ZIP)** and **Encrypt Attachment**  
- Set **Attachment Password** to: `Report@2025`  
- Set **Password Hint** to: `Password: Report@current year`  
- The email body automatically includes the password hint  

#### 10.5.4 Edit/Delete Template  

- Edit: Click **Edit**, modify, then save  
- Delete: Click **Delete**, confirm to delete  

---

## 11. User Management  

**Permission Required**: Admin role only  

Path: Left Menu → User Management  

### 11.1 User List  

**List Fields**:  
- Username  
- Full Name  
- Email  
- Role(s) (can be multiple)  
- Status (Enabled/Disabled)  
- Creation Time  

**Filters**:  
- Search (by username or email)  
- Status  
- Role  

### 11.2 Create User  

1. Click **Create User** button  
2. Fill in information:  
   - **Username**: Login account (required, at least 3 characters, unique)  
   - **Password**: Login password (required, at least 6 characters)  
   - **Confirm Password**: Re‑enter password (required)  
   - **Email**: Email address (required, format validated, unique)  
   - **Full Name**: Real name (optional)  
   - **Role(s)**: Select one or more roles (required)  
     - Admin: Administrator  
     - Reviewer: Approver  
     - Operator: Operator  
     - Executor: Executor  
   - **Status**: Enabled/Disabled  
3. Click **Save**  

**Note**:  
- Username and email must be unique  
- Passwords are stored with Bcrypt encryption  
- Users can have multiple roles; permissions are determined by the highest‑level role  

### 11.3 Edit User  

1. Click **Edit** button in the list  
2. Modify user information (leave password field blank to keep unchanged)  
3. Click **Save**  

### 11.4 Reset Password  

1. Click **Reset Password** button in the list  
2. Enter new password and confirm  
3. Click **Confirm**  

**Recommendation**:  
- Notify the user of the new password  
- Advise the user to change password after first login  

### 11.5 Delete User  

1. Click **Delete** button in the list  
2. Confirm to delete  

**Note**:  
- Deletion is irreversible  
- Confirm the user no longer needs system access before deletion  

### 11.6 Role Management  

Path: User Management → Role Management  

**Features**:  
- View all roles  
- Edit role description  
- Configure role menu permissions (advanced feature, usually no need to modify)  

**Role List Fields**:  
- Role Name  
- Description  
- User Count  
- Menu Count  
- Update Time  

**Edit Role Description**:  
1. Click **Edit Description** button  
2. Modify role description text  
3. Click **Save**  

**Configure Menu Permissions**:  
1. Click **Configure Permissions** button  
2. Check menus accessible by this role  
3. Click **Save**  

---

## 12. System Settings  

**Permission Required**: Admin role only  

Path: Left Menu → System Settings  

### 12.1 SMTP Configuration (Deprecated)  

**Note**: SMTP configuration functionality has been migrated to the **Sender Management** module; each sender has independent SMTP settings.  

If this page still appears, refer to [10.4 Sender Management](#104-sender-management).  

### 12.2 System Parameters  

Path: System Settings → System Parameters  

**Configurable Items**:  

| Parameter                           | Description                                      | Default Value                             |
| ----------------------------------- | ------------------------------------------------ | ----------------------------------------- |
| **System Name**                     | Display name of the system                       | Automated Reporting & Distribution System |
| **Max Concurrent Tasks**            | Maximum number of tasks executing simultaneously | 5                                         |
| **Task Timeout (seconds)**          | Maximum execution duration for a single task     | 300                                       |
| **Execution Record Retention Days** | Retention period for execution‑history data      | 90                                        |
| **Log Level**                       | System log level (DEBUG/INFO/WARNING/ERROR)      | INFO                                      |
| **Timezone**                        | System timezone                                  | Asia/Shanghai                             |
| **Language**                        | Default system language (Chinese/English)        | Chinese                                   |

**Modification Steps**:  
1. Modify the desired parameters  
2. Click **Save Settings**  
3. Some parameters may require service restart to take effect  

---

## 13. FAQ  

### 13.1 Login Issues  

**Q1: Forgot password?**  

A: Contact the system administrator (Admin role), who can reset your password in **User Management**.  

**Q2: Automatically logged out after some time?**  

A: System session validity is 60 minutes; after timeout, re‑login is required for security.  

**Q3: “Login expired, please re‑login” prompt?**  

A: JWT token has expired; click OK to return to login page and log in again.  

---

### 13.2 Data Source Issues  

**Q4: Test connection fails with “Connection timeout”?**  

A: Check:  
1. Is the database server running?  
2. Is network reachable (ping test)?  
3. Is firewall port open?  
4. Are host address and port correct?  

**Q5: “Username or password incorrect” prompt?**  

A: Verify:  
1. Are database credentials correct?  
2. Does the account have access permissions?  
3. Does password contain special characters (may need escaping)?  

**Q6: Why is a read‑only account recommended?**  

A: To prevent accidental or malicious SQL from modifying or deleting data, ARDS only supports SELECT queries; using a read‑only account is safer.  

---

### 13.3 SQL Script Issues  

**Q7: SQL statement saving prompts “Forbidden keyword”?**  

A: The system only allows SELECT queries; the following are prohibited:  
- UPDATE, DELETE, INSERT (data modification)  
- DROP, TRUNCATE, ALTER, CREATE (schema changes)  
- GRANT, REVOKE (privilege operations)  
- EXEC, EXECUTE, CALL (stored procedures)  

**Q8: How to use date variables in SQL?**  

A: Use `${}` around the variable name, e.g.:  
```sql
SELECT * FROM orders WHERE order_date = '${yesterday}'
```
System automatically replaces with the previous day’s date. Supported variables see [6.3.3 Dynamic Date Variables](#633-dynamic-date-variables).  

**Q9: SQL test execution succeeds, but task execution fails?**  

A: Possible causes:  
1. Different parameter configurations (test vs. task)  
2. Data volume too large causing timeout  
3. Data source unavailable during task execution  

Suggestions: Check task parameter configuration, examine execution log to locate issue.  

---

### 13.4 Task Scheduling Issues  

**Q10: Task is Active but not executing automatically?**  

A: Check:  
1. Is task status **Active** (not Pending Approval or Inactive)?  
2. Has schedule time arrived (check “Next Execution Time”)?  
3. Is the system scheduler running normally (contact administrator)?  

**Q11: How to understand Cron expressions?**  

A: Cron format: `minute hour day month day‑of‑week`, e.g.:  
- `0 8 * * *`: Every day at 08:00  
- `30 9 * * 1‑5`: Monday to Friday at 09:30  
- `0 0 1 * *`: 1st day of every month at 00:00  

Use an online Cron‑expression generator for assistance.  

**Q12: Can a task have multiple execution times?**  

A: Yes. For “Daily” schedule type, click **Add Time** to add up to 5 execution time points.  

---

### 13.5 Email Delivery Issues  

**Q13: Task execution succeeds, but email not received?**  

A: Check:  
1. Are sender SMTP settings correct?  
2. Are recipient email addresses valid?  
3. Is email filtered to spam?  
4. Check mail‑delivery status in execution log.  

**Q14: How to configure Gmail as sender?**  

A:  
1. Enable Gmail “Two‑Step Verification”  
2. Generate an “App‑specific password” (16‑digit)  
3. Use the app‑specific password in sender configuration  
4. SMTP Host: `smtp.gmail.com`, Port: `587`, Enable TLS  

**Q15: Email attachment too large, causing send failure?**  

A: Suggestions:  
1. Limit SQL query result rows (add LIMIT in script)  
2. Use CSV format instead of Excel (smaller file)  
3. Check **Compress Attachment** option  

---

### 13.6 Permission Issues  

**Q16: “No permission to access this resource” prompt?**  

A: Your role does not have permission for this feature. Contact administrator:  
1. Confirm the functionality you need  
2. Administrator can assign the appropriate role  

**Q17: Why can’t I see the “New Task” button?**  

A: Creating tasks requires Operator or Admin role. If you are an Executor, you can only view and execute tasks, not create them.  

---

### 13.7 Execution History Issues  

**Q18: How to download a report from a failed execution?**  

A: Failed tasks do not generate report files, so download is not possible. Check execution log to troubleshoot the failure, fix, and re‑execute.  

**Q19: How long are report files kept?**  

A: According to “Execution Record Retention Days” in System Settings (default 90 days), expired execution records and files are automatically cleaned.  

---

### 13.8 Other Issues  

**Q20: Which browsers are supported?**  

A: Recommended modern browsers:  
- Google Chrome (recommended)  
- Microsoft Edge  
- Mozilla Firefox  
- Safari (macOS)  

Internet Explorer is not recommended.  

**Q21: How to contact technical support?**  

A: Contact system administrator or IT department.  

**Q22: Does the system support internationalization?**  

A: Yes. The system provides Chinese and English languages; switch using the language‑selector button in the top‑right corner after login.  

---

## Appendix A: Glossary  

| Term              | English                                   | Description                                       |
| ----------------- | ----------------------------------------- | ------------------------------------------------- |
| ARDS              | Automated Reporting & Distribution System | Automated Reporting & Distribution System         |
| Data Source       | Data Source                               | Database connection configuration                 |
| SQL Script        | SQL Script                                | Data query statement                              |
| Report Task       | Report Task                               | Automated report generation and distribution task |
| Scheduling        | Scheduling                                | Timed‑execution configuration                     |
| Cron Expression   | Cron Expression                           | Unix‑style timed‑task configuration format        |
| Approval Workflow | Approval Workflow                         | Script and task submit‑approve mechanism          |
| Execution History | Execution History                         | Task‑run records                                  |
| Recipient Group   | Recipient Group                           | Batch‑management group for mail recipients        |
| Mail Template     | Mail Template                             | Pre‑defined mail subject and body                 |
| JWT               | JSON Web Token                            | Token for authentication                          |
| RBAC              | Role‑Based Access Control                 | Role‑Based Access Control                         |

---

## Appendix B: Keyboard Shortcuts  

| Function | Shortcut | Description            |
| -------- | -------- | ---------------------- |
| Save     | Ctrl + S | Save content in editor |
| Find     | Ctrl + F | Find text on page      |
| Refresh  | F5       | Refresh current page   |

---

## Appendix C: System Architecture Diagram  

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                      │
│  (React + Ant Design + TypeScript)                           │
│  Login, Dashboard, Data Sources, Scripts, Tasks,             │
│  Approval, Mail, Settings, etc.                              │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTP/HTTPS (JWT Authentication)
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                     Backend API Layer                         │
│  (FastAPI + Python)                                          │
│  RESTful APIs: Authentication, Data Sources, Scripts,        │
│  Tasks, Execution, Mail, etc.                                │
└───────────┬────────────┬────────────┬───────────────────────┘
            │            │            │
            ▼            ▼            ▼
┌────────────────┐ ┌────────────────┐ ┌────────────────────┐
│  Database Layer │ │ Task Scheduler  │ │ Execution Engine    │
│  (PostgreSQL)  │ │ (APScheduler)   │ │ (DatabaseExecutor) │
│  Users, Roles  │ │ Cron Scheduling │ │ Data Query         │
│  Data Sources, │ │ Auto‑trigger    │ │ Excel/CSV Generation│
│  Scripts, Tasks,│ │                 │ │ Mail Delivery      │
│  Execution Records│ │                 │ │                    │
└────────────────┘ └────────────────┘ └────────────────────┘
            │                              │
            ▼                              ▼
┌──────────────────────────────────────────────────────────┐
│                   External Systems                         │
│  - Target Databases (MySQL/PostgreSQL/Oracle/SQL Server)  │
│  - SMTP Mail Servers                                      │
└──────────────────────────────────────────────────────────┘
```

---

