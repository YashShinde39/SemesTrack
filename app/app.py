from fastapi import FastAPI

app=FastAPI()

@app.get("/hello-world")
def hello_world():
    print('User requested hello world')
    return {'message':'Hello World'}

@app.post('/login')
def login():
    print('User requested login')
    return {'message':'Login successful'}