from rich import print
from ollama import Client
from tools.tool_list import tool_list

available_tools = tool_list()
client = Client()
model = 'gpt-oss:20b'


# gpt-oss can call tools while "thinking"
# a loop is needed to call the tools and get the results
def chat_with_functions(chat_content, show_thinking=False):
    style_prompt = [{'role': 'system', 'content': 'You are a directors assistant. Be to the point, no greetings or '
                                                  'post-message fluff. Focus on providing pure answers.'}]
    chat_content = style_prompt + chat_content

    final = True
    while True:
        response_stream = client.chat(
            model=model,
            messages=chat_content,
            tools=list(available_tools.values()),
            stream=True
        )

        tool_calls = []
        thinking = ''
        content = ''

        for chunk in response_stream:
            if chunk.message.tool_calls:
                tool_calls.extend(chunk.message.tool_calls)
            if chunk.message.content:
                content += chunk.message.content
                if final:
                    print('\n\n' + '=' * 10)
                    print('Final result: ')
                    final = False
                print(chunk.message.content, end='', flush=True)
            if chunk.message.thinking and show_thinking:
                thinking += chunk.message.thinking
                print(chunk.message.thinking, end='', flush=True)

        # add assistant message so the model sees its own tool calls/content
        assistant_msg = {'role': 'assistant', 'content': content}
        if tool_calls:
            assistant_msg['tool_calls'] = tool_calls
        if thinking:
            assistant_msg['thinking'] = thinking
        chat_content.append(assistant_msg)
        print()

        if tool_calls:
            for tc in tool_calls:
                fn = available_tools.get(tc.function.name)
                print('\nCalling tool:', tc.function.name, 'with arguments:', tc.function.arguments)
                if fn:
                    result = str(fn(**tc.function.arguments))
                    print('Tool result:', result + '\n')
                else:
                    result = f"Tool {tc.function.name} not found"
                    print(result + '\n')

                tool_msg = {'role': 'tool', 'content': result, 'tool_name': tc.function.name}
                chat_content.append(tool_msg)  # <-- critical
                yield tool_msg
            # loop again so the model can use tool results
            continue
        else:
            # no tool calls => we are done
            break


messages = [{'role': 'user', 'content': 'Make the cube a fourth of the size then make it spin.'}]
for message in chat_with_functions(messages):
    print(message)
