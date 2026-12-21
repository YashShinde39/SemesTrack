from fastapi import FastAPI, HTTPException

app=FastAPI()

users= {
    "Yash": {
        "email": "yash@example.com",
        "password": "yash123"
    },
    "Rahul": {
        "email": "rahul@example.com",
        "password": "rahul123"
    },
    "Mandip": {
        "email": "mandip@example.com",
        "password": "mandip123"
    },
    "Raja": {
        "email": "raja@example.com",
        "password": "raja123"
    },
    "Amit": {
        "email": "amit@example.com",
        "password": "amit123"
    }
}

@app.get("/users")
def get_users(limit: int = 0):
    if limit>0:
        return list(users.values())[:limit]
    return users

@app.post('/register')
def register(name:str, email:str, password:str):
    print('User requested registration')
    if email not in users:
        users[email] = {'name': name, 'password': password}
        return {'message': 'Registration successful'}
    else:
        raise HTTPException(status_code=409, detail='email already registered with an account')

@app.post('/login')
def login(email:str, password:str):
    print('User requested login')
    if email in users and users[email]['password']==password:
        return {'message': 'Login successful'}
    else:
        raise HTTPException(status_code=404, detail='user not registered')

@app.put('/update-password')
def update_password(email:str, old_password:str, new_password:str):
    print(f'User with email: {email} changing password')
    if email not in users:
        return {'message': 'User not registered'}
    if old_password!=new_password:
        users[email]['password']=new_password
        return {'message': 'pasword changed successfullly'}
    else:
        return {'message': 'new password cannot be equal to old password'}

@app.get('/{email}/get-details')
def get_details(email: str):
    if email in users:
        return users.get(email)
    else:
        raise HTTPException(status_code=404, detail=f'user with email: {email} not registered')