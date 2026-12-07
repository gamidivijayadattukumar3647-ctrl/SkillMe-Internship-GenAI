from dotenv import load_dotenv
import os
from openai import AuthenticationError, OpenAI
from prompts import system_prompt
history={}
load_dotenv()  # Load environment variables from .env file
def quiz_me(topic,n_quest):
    api_key = os.getenv("GROQ_API_KEY")
    client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
        )
    
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                    {
                        "role": "system",
                        "content": "You are an agent to generate a quiz on the topic that client asked. Generate a quiz with "+n_quest+" questions on the topic of "+topic+" and provide options to user selection and later check the answers what user provide and"
                        " allocate marks for correct answers do not provide any answers for questions.explain wrong answer option selected questions"
    ,
                    },
                    {"role": "user", "content": topic},
                ],
                temperature=0.3,
            )
    except AuthenticationError:
        print("Error: Authentication failed (HTTP 401).")
        print("Your Groq API key is missing, invalid, expired, or revoked.")
        print("Create a new key and set GROQ_API_KEY again.")
        return
    answer = response.choices[0].message.content
    print(f"{answer}")
    st=""
    for i in range(0,int(n_quest)):
        user_ans = input(f"Enter your answer for question {i+1}: ")
        st+=user_ans
        response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
                            {
                                "role": "system",
                                "content": "Check the answers provided in a list line wise 1st letter for 1st question and 2nd for 2nd question like that in a "+st+
                                "Check the answers and provide marks for correct answers and explain wrong answer options selected by user"
                                "If any Question is wrong provide an explanation for it"
                                
            ,
                            },
                            {"role": "user", "content": topic},
                        ],
        temperature=0.3,
                    )
    answer = response.choices[0].message.content
    print(f"{answer}")
            
            

    #history[question]=answer
    print("=" * 60)
    


def ask_llm(question):
    api_key = os.getenv("GROQ_API_KEY")
    #if not api_key:
        #print("Error: GROQ_API_KEY is not set.")
        #print("Set it in PowerShell with: $env:GROQ_API_KEY='your-new-key'")
        #return

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
,
                },
                {"role": "user", "content": question},
            ],
            temperature=0.3,
        )
    except AuthenticationError:
        print("Error: Authentication failed (HTTP 401).")
        print("Your Groq API key is missing, invalid, expired, or revoked.")
        print("Create a new key and set GROQ_API_KEY again.")
        return

    answer = response.choices[0].message.content
    print(f"Answer: {answer}")
    history[question]=answer
    print("=" * 60)


while True:
    print("Type quit for exit // Type history to know gpt history // type question to ask a query")
    option=input()
    if option.lower().strip() == "quit":
        break
    elif option.lower().strip() == "history":
        for key,value in history.items():
            print(f"Question:{key}")
            print(f"Answer:{value}")
    elif option.lower().strip()=="question":    
        question = input("Enter a Query:")
        ask_llm(question)
    elif option.lower().strip()=="quiz":
        topic = input("Enter topic to quiz you :")
        n_quest = input("Enter how many questions you want:")
        quiz_me(topic,n_quest)


