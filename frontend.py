import streamlit as st
import requests
import base64
import urllib.parse

st.set_page_config(page_title="📝Notes App",layout="wide")

if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None


def get_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def login_page():
    st.title("📝Welcome to Notes")

    #Simple form with two buttons
    email = st.text_input("Email:")
    password = st.text_input("Password:",type="password")

    #Log in
    if email and password:
        col1,col2 = st.columns(2)

        with col1:
            if st.button("Login",type="primary",use_container_width=True):
                login_data = {"username":email,"password":password}
                response = requests.post("http://localhost:8000/auth/jwt/login",data=login_data)

                if response.status_code == 200:
                    token_data = response.json()
                    st.session_state.token = token_data["access_token"]

                    #Get user info
                    user_response = requests.get("http://localhost:8000/users/me",headers=get_headers())
                    if user_response.status_code == 200:
                        st.session_state.user = user_response.json()
                        st.rerun()
                    else:
                        st.error("Failed to get user info")
                else:
                    st.error("Invalid email or password!")
        #Register
        with col2:
            if st.button("Sign Up",type="secondary",use_container_width=True):
                #Register using fastapi users
                signup_data = {"email":email,"password":password}
                response = requests.post("http://localhost:8000/auth/register",json=signup_data)

                if response.status_code == 201:
                    st.success("Account created! Click Login now.")

                else:
                    error_detail = response.json().get("detail","Registration Failed")
                    st.error(f"Failed to Register: {error_detail}")
    else:
        st.info("Enter your email and password above")

def create_note():
    st.title("📝Create a note!")
    caption = st.text_area("Caption:",placeholder="")
    content = st.text_area("Content",placeholder="")

    if st.button("Create",type="primary"):
        with st.spinner("Creating..."):
            data = {"caption":caption, "content":content}
            response = requests.post("http://localhost:8000/create_note",data=data,headers=get_headers())

            if response.status_code == 200:
                st.success("Note created!")
                st.rerun()
            else:
                st.error("Note creation failed")


def all_notes():
    st.title("📝My notes")

    response = requests.get("http://localhost:8000/notes",headers=get_headers())
    if response.status_code == 200:
        notes = response.json()["notes"]

        if not notes:
            st.info("No notes yet! Make sure to make one.")
            return

        for note in notes:
            st.markdown("---")
            col1,col2 = st.columns([4,1])
            with col1:
                st.markdown(f"{note['created_at'][:10]}")
                st.markdown(f"### {note['caption']}")
                st.write(note["content"])
            with col2:
                if note.get("is_owner",False):
                    if st.button("🗑️", key=f"delete_{note['id']}", help="Delete post"):
                        response = requests.delete(f"http://localhost:8000/notes/{note['id']}",headers=get_headers())
                        if response.status_code == 200:
                            st.success("Note deleted!")
                            st.rerun()
                        else:
                            st.error("Failed to delete the note")




#+
#  Main app logic
if st.session_state.user is None:
    login_page()
else:
     # Sidebar navigation
    st.sidebar.title(f"👋 Hi {st.session_state.user['email']}!")

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.session_state.token = None
        st.rerun()

    st.sidebar.markdown("---")
    page = st.sidebar.radio("Navigate:", ["🏠 Feed", "📝Create note"])

    if page == "🏠 Feed":
        all_notes()
    else:
        create_note()
