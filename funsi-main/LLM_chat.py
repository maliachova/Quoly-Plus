from LLM import LLMHandler

class LLMChatHandler:
    def __init__(self, model):
        self.model = model.lower()

        if self.model not in ['gpt', 'llama', 'claude']:
            raise ValueError("Unsupported model. Choose from 'gpt', 'llama', or 'claude'.")

        self.LLMHandler = LLMHandler(self.model)
        self.messages = []

    def send_message(self, message):
        self.messages.append({"role": "user", "message": message})
        self.messages.append({"role": "assistant", "message": response})
        return response

message = {"Hello, how are you?"}
chat_handler = LLMHandler('claude')
response = chat_handler.send_message(message)

# (role  = "user", message=
#     {"I will give you 2 code snippets and you have to analyze all their functionalities with tags."
# "Here is the first code snippet:    'if (book != null && borrowedBooks.contains(book)) {borrowedBooks.remove(book); book.returnBook();}' "

# "Here is the second code snippet:'switch (item) { case null:  break; default:if (listedItems.Contains(item)){listedItems.Remove(item);item.ReturnItem(); }break;}' Print the tags only seperately for each snippet under tags1 and tags2. Do it in one line for each snippet seperated by commas"})

print(response)
