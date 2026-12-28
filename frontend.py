import os
import streamlit as st
import requests

st.set_page_config(page_title="SemesTrack", layout="wide")

API_URL = os.getenv('API_URL', 'http://localhost:8000')

# Initialize session state
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None


def get_headers():
    """Get authorization headers with token"""
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def logout():
    st.session_state.user = None
    st.session_state.token = None
    st.rerun()


def login_page():
    st.title("🚀 Welcome to SemesTrack")

    # Simple form with two buttons
    email = st.text_input("Email:")
    password = st.text_input("Password:", type="password")

    if email and password:
        col1, col2 = st.columns(2)

        with col1:
            if st.button("Login", type="primary", use_container_width=True):
                # Login using FastAPI Users JWT endpoint
                login_data = {"username": email, "password": password}
                response = requests.post(f"{API_URL}/auth/jwt/login", data=login_data)

                if response.status_code == 200:
                    token_data = response.json()
                    st.session_state.token = token_data["access_token"]

                    # Get user info
                    user_response = requests.get(f"{API_URL}/users/me", headers=get_headers())
                    if user_response.status_code == 200:
                        st.session_state.user = user_response.json()
                        st.rerun()
                    else:
                        st.error("Failed to get user info")
                else:
                    st.error("Invalid email or password!")

        with col2:
            if st.button("Sign Up", type="secondary", use_container_width=True):
                # Register using FastAPI Users
                signup_data = {"email": email, "password": password}
                response = requests.post(f"{API_URL}/auth/register", json=signup_data)

                if response.status_code == 201:
                    st.success("Account created! Click Login now.")
                else:
                    error_detail = response.json().get("detail", "Registration failed")
                    st.error(f"Registration failed: {error_detail}")
    else:
        st.info("Enter your email and password above")


def upload_page():
    st.title("📤 Upload Study Material")

    uploaded_file = st.file_uploader("Choose a file", type=['pdf', 'doc', 'docx', 'xls', 'xlsx', 'png', 'jpg', 'jpeg', 'mp4', 'avi', 'mov', 'mkv', 'webm'])
    caption = st.text_area("Caption:", placeholder="What is this material about?")

    if uploaded_file and st.button("Upload", type="primary"):
        if not caption.strip():
            st.warning("Please add a caption")
            return

        with st.spinner("Uploading..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            data = {"caption": caption}
            response = requests.post(f"{API_URL}/upload", files=files, data=data, headers=get_headers())

        if response.status_code == 200:
            st.success("Uploaded!")
        elif response.status_code == 401:
            logout()  # token expired
        else:
            st.error(f"Upload failed: {response.text}")


def feed_page():
    st.title("📚 My Materials")

    response = requests.get(f"{API_URL}/feed", headers=get_headers())
    if response.status_code == 401:
        logout()  # token expired
    if response.status_code != 200:
        st.error(f"Failed to load materials: {response.text}")
        return

    # the backend only returns the logged in user's materials
    materials = response.json()["materials"]

    if not materials:
        st.info("Nothing here yet. Upload your first material.")
        return

    for material in materials:
        st.markdown("---")

        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"**{material['caption']}** • {material['created_at'][:10]}")
        with col2:
            if st.button("🗑️", key=f"delete_{material['id']}", help="Delete material"):
                delete_response = requests.delete(f"{API_URL}/delete/{material['id']}", headers=get_headers())
                if delete_response.status_code == 200:
                    st.rerun()
                else:
                    st.error(f"Failed to delete: {delete_response.text}")

        if material['file_type'] == 'video':
            st.video(material['url'], width=300)
        elif material['file_type'] == 'image':
            st.image(material['url'], width=300)
        else:
            st.link_button(f"📄 Open {material['file_name']}", material['url'])


# Main app logic
if st.session_state.user is None:
    login_page()
else:
    # Sidebar navigation
    st.sidebar.title(f"👋 Hi {st.session_state.user['email']}!")

    if st.sidebar.button("Logout"):
        logout()

    st.sidebar.markdown("---")
    page = st.sidebar.radio("Navigate:", ["📚 Materials", "📤 Upload"])

    if page == "📚 Materials":
        feed_page()
    else:
        upload_page()