from ollama import chat

MODEL = "qwen2.5:3b"

CITY_TEMPERATURES = {
    "bengaluru": "24°C",
    "chennai": "31°C",
    "mumbai": "29°C",
    "delhi": "19°C",
}


def get_temperature(city: str) -> str:
    """Get the current temperature for a given city using predefined data."""
    temp = CITY_TEMPERATURES.get(city.strip().lower())
    if temp:
        return f"The temperature in {city.title()} is {temp}."
    return f"Temperature data for '{city}' is not available."


def run_weather_assistant(user_prompt: str) -> str:
    messages = [{"role": "user", "content": user_prompt}]
    tools = [get_temperature]

    response = chat(model=MODEL, messages=messages, tools=tools)
    messages.append(response.message)

    if response.message.tool_calls:
        for tool_call in response.message.tool_calls:
            fn_name = tool_call.function.name
            args = tool_call.function.arguments or {}

            if fn_name == "get_temperature":
                tool_result = get_temperature(**args)
            else:
                tool_result = f"Unknown tool: {fn_name}"

            messages.append({
                "role": "tool",
                "tool_name": fn_name,
                "content": tool_result,
            })

        final_response = chat(model=MODEL, messages=messages, tools=tools)
        return final_response.message.content

    return response.message.content


if __name__ == "__main__":
    print(run_weather_assistant("What is the temperature in Bengaluru right now?"))