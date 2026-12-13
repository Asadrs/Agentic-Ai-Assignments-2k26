from ollama import chat

MODEL = "qwen2.5:3b"

LEAVE_BALANCES = {
    "EMP101": 14,
    "EMP102": 5,
    "EMP103": 0,
    "EMP104": 20,
}


def get_employee_leave_balance(employee_id: str) -> str:
    """Retrieve the available leave balance for an employee."""
    emp_id = employee_id.strip().upper()
    if emp_id not in LEAVE_BALANCES:
        return f"Employee {emp_id} not found."
    return f"Employee {emp_id} has {LEAVE_BALANCES[emp_id]} leave days available."


def check_leave_eligibility(employee_id: str, requested_days: int) -> str:
    """Check whether an employee is eligible for the requested number of leave days."""
    emp_id = employee_id.strip().upper()
    if emp_id not in LEAVE_BALANCES:
        return f"Employee {emp_id} not found; cannot verify eligibility."

    balance = LEAVE_BALANCES[emp_id]
    if requested_days <= 0:
        return f"Requested days ({requested_days}) must be a positive number."
    if balance >= requested_days:
        return (
            f"Eligible: Employee {emp_id} has {balance} days available, "
            f"which covers the {requested_days} requested day(s)."
        )
    return (
        f"Not eligible: Employee {emp_id} only has {balance} day(s) available, "
        f"but {requested_days} day(s) were requested."
    )


def run_leave_assistant(user_prompt: str) -> str:
    messages = [{"role": "user", "content": user_prompt}]
    tools = [get_employee_leave_balance, check_leave_eligibility]
    available_tools = {
        "get_employee_leave_balance": get_employee_leave_balance,
        "check_leave_eligibility": check_leave_eligibility,
    }

    while True:
        response = chat(model=MODEL, messages=messages, tools=tools)
        messages.append(response.message)

        if not response.message.tool_calls:
            return response.message.content

        for tool_call in response.message.tool_calls:
            fn_name = tool_call.function.name
            args = tool_call.function.arguments or {}
            fn = available_tools.get(fn_name)
            result = fn(**args) if fn else f"Tool '{fn_name}' is not available."

            messages.append({
                "role": "tool",
                "tool_name": fn_name,
                "content": str(result),
            })


if __name__ == "__main__":
    print(run_leave_assistant("Can employee EMP102 take 7 days of leave? Check their balance first."))