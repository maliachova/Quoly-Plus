from quoly_func import handleChoice
from fun_assess import getTags

message = input("Enter the function call or snippet to analyze: ")
getTags([message], ["user_snippet"],  filename="tags/user_snippet_tags.txt")
print("Choose an option:")
print("1. Most functionally similar snippets")
print("2. Most syntactically similar snippets")
print("3. Most maintainable snippets")

choice = input("Enter 1, 2, or 3: ")

if choice == "1":
    print("Finding most functionally similar snippets...")
    handleChoice("1")
elif choice == "2":
    print("Finding most syntactically similar snippets...")
    handleChoice("2")
elif choice == "3":
    print("Finding most maintainable snippets...")
    handleChoice("3")
else:
    print("Invalid choice.")
