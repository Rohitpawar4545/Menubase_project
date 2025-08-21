import streamlit as st
from googleapiclient.discovery import build
import smtplib
from email.mime.text import MIMEText
import pywhatkit as kit
import datetime
from twilio.rest import Client
import paramiko
import boto3
import time
from botocore.exceptions import ClientError
import openai
import tempfile
import os
from instagrapi import Client as InstaClient
import cv2
import numpy as np
from PIL import Image
import docker
import folium
from streamlit_folium import folium_static
import requests
import json
from streamlit.components.v1 import html
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

st.set_page_config(page_title="Multi-Tool Dashboard", layout="centered")
st.title("🛠️ Python Multi-Tool Dashboard")

# Grouped Sidebar Sections
tool_groups = {
    "🧰 Python Utilities": [
        "Email Sender",
        "WhatsApp Message Sender",
        "Twilio SMS Sender",
        "Twilio Voice Caller",
        "Instagram Photo Uploader"
    ],
    "☁️ AWS Tools": [
        "AWS EC2 Manager",
        "AWS S3 Uploader",
        "AWS S3 Uploader (Simple)"
    ],
    "🖥️ Others": [
        "Linux SSH Terminal",
        "AI Student Guider",
        "Docker Manager via SSH",
        "Camera Capture Tool",
        "Live Location Viewer"
    ],
    "🌐 JavaScript Tools": [
        "IP Information",
        "Camera Capture",
        "Product Recommendation"
    ]
}
selected_group = st.sidebar.radio("📂 Select Section", list(tool_groups.keys()))
menu = st.sidebar.selectbox("🔧 Select Tool", tool_groups[selected_group])

# 1. Google Search
if menu == "Google Search":
    st.header("🔍 Google Search")
    API_KEY = os.getenv("GOOGLE_API_KEY")
    CSE_ID = os.getenv("GOOGLE_CSE_ID")

    def google_search(query):
        service = build("customsearch", "v1", developerKey=API_KEY)
        res = service.cse().list(q=query, cx=CSE_ID).execute()
        return res['items']

    query = st.text_input("Enter search query:")
    if st.button("Search"):
        if query:
            try:
                results = google_search(query)
                for item in results:
                    st.subheader(item['title'])
                    st.write(item['link'])
                    st.write(item['snippet'])
                    st.markdown("---")
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.warning("Please enter a search query")

# 2. Email Sender
elif menu == "Email Sender":
    st.header("📧 Email Sender")
    sender_email = os.getenv("EMAIL_ADDRESS")
    app_password = os.getenv("EMAIL_APP_PASSWORD")

    to_email = st.text_input("Recipient Email")
    subject = st.text_input("Subject")
    message = st.text_area("Message Body")

    if st.button("Send Email"):
        try:
            msg = MIMEText(message)
            msg['Subject'] = subject
            msg['From'] = sender_email
            msg['To'] = to_email

            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(sender_email, app_password)
                server.sendmail(sender_email, [to_email], msg.as_string())

            st.success("✅ Email sent successfully!")
        except Exception as e:
            st.error(f"Error: {e}")

# 3. WhatsApp Message Sender
elif menu == "WhatsApp Message Sender":
    st.header("💬 WhatsApp Message Sender")
    phone = st.text_input("Phone Number (e.g., +91XXXXXXXXXX)")
    message = st.text_area("Message")
    send_now = st.checkbox("Send instantly")

    if st.button("Send Message"):
        if phone and message:
            try:
                now = datetime.datetime.now()
                hour = now.hour
                minute = now.minute + 2

                if send_now:
                    kit.sendwhatmsg_instantly(phone_no=phone, message=message, wait_time=15)
                else:
                    kit.sendwhatmsg(phone_no=phone, message=message, time_hour=hour, time_min=minute)
                st.success("✅ Message scheduled/sent successfully!")
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.warning("Please enter both phone number and message")

# 4. Twilio SMS Sender
elif menu == "Twilio SMS Sender":
    st.header("📲 Twilio SMS Sender")
    ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
    AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE = os.getenv("TWILIO_PHONE")

    recipient = st.text_input("To Phone Number (e.g., +91...)")
    body = st.text_area("SMS Body")

    if st.button("Send SMS"):
        if not all([ACCOUNT_SID, AUTH_TOKEN, TWILIO_PHONE, recipient, body]):
            st.warning("Please fill all fields")
        else:
            try:
                client = Client(ACCOUNT_SID, AUTH_TOKEN)
                message = client.messages.create(body=body, from_=TWILIO_PHONE, to=recipient)
                st.success(f"✅ SMS sent! SID: {message.sid}")
            except Exception as e:
                st.error(f"Error: {e}")

# 5. Twilio Voice Caller
elif menu == "Twilio Voice Caller":
    st.header("📞 Twilio Voice Caller")
    ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
    AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE = os.getenv("TWILIO_PHONE")

    to_number = st.text_input("Recipient Phone Number", "+91XXXXXXXXXX")
    voice_message = st.text_area("Call Message", "Hello! This is a test call using Python.")

    if st.button("📞 Call Now"):
        if not all([ACCOUNT_SID, AUTH_TOKEN, TWILIO_PHONE, to_number, voice_message]):
            st.warning("Please fill all fields")
        else:
            twiml_url = "http://demo.twilio.com/docs/voice.xml"
            try:
                client = Client(ACCOUNT_SID, AUTH_TOKEN)
                call = client.calls.create(to=to_number, from_=TWILIO_PHONE, url=twiml_url)
                st.success(f"✅ Call initiated! SID: {call.sid}")
            except Exception as e:
                st.error(f"Error: {e}")

# 6. Instagram Photo Uploader
elif menu == "Instagram Photo Uploader":
    st.header("📸 Instagram Photo Uploader")

    with st.expander("🔐 Enter Instagram Login Details"):
        username = st.text_input("Username", key="insta_user")
        password = st.text_input("Password", type="password", key="insta_pass")

    uploaded_file = st.file_uploader("📤 Upload an image", type=["jpg", "jpeg", "png"])
    caption = st.text_area("📝 Caption", value="🚀 Just uploaded via Python! #Python #DevOps #Automation")

    if st.button("🚀 Upload to Instagram"):
        if not username or not password:
            st.error("⚠️ Please enter both username and password.")
        elif not uploaded_file:
            st.error("⚠️ Please upload an image first.")
        else:
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
                    tmp_file.write(uploaded_file.read())
                    tmp_path = tmp_file.name

                cl = InstaClient()
                cl.login(username, password)
                cl.photo_upload(tmp_path, caption)

                st.success("✅ Photo uploaded successfully!")
                os.remove(tmp_path)
            except Exception as e:
                st.error(f"❌ Upload failed: {e}")

# 7. AWS EC2 Manager
elif menu == "AWS EC2 Manager":
    st.header("☁️ AWS EC2 Manager")

    aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    region = os.getenv("AWS_REGION")
    ami_id = os.getenv("AWS_DEFAULT_AMI")
    instance_type = os.getenv("AWS_DEFAULT_INSTANCE_TYPE")
    key_name = os.getenv("AWS_KEY_PAIR")
    security_group_id = os.getenv("AWS_SECURITY_GROUP")

    def launch_instance():
        try:
            ec2 = boto3.client("ec2", 
                             aws_access_key_id=aws_access_key,
                             aws_secret_access_key=aws_secret_key,
                             region_name=region)

            response = ec2.run_instances(
                ImageId=ami_id,
                InstanceType=instance_type,
                KeyName=key_name,
                MaxCount=1,
                MinCount=1,
                SecurityGroupIds=[security_group_id],
                TagSpecifications=[{
                    "ResourceType": "instance",
                    "Tags": [{"Key": "Name", "Value": "MyInstance"}]
                }]
            )
            instance_id = response['Instances'][0]['InstanceId']
            waiter = ec2.get_waiter('instance_running')
            waiter.wait(InstanceIds=[instance_id])
            return instance_id
        except Exception as e:
            st.error(f"Launch Error: {e}")
            return None

    def get_public_ip(instance_id):
        try:
            ec2 = boto3.client("ec2", 
                             aws_access_key_id=aws_access_key,
                             aws_secret_access_key=aws_secret_key,
                             region_name=region)
            desc = ec2.describe_instances(InstanceIds=[instance_id])
            return desc['Reservations'][0]['Instances'][0].get('PublicIpAddress')
        except:
            return None

    def terminate_instance(instance_id):
        try:
            ec2 = boto3.client("ec2", 
                             aws_access_key_id=aws_access_key,
                             aws_secret_access_key=aws_secret_key,
                             region_name=region)
            ec2.terminate_instances(InstanceIds=[instance_id])
            waiter = ec2.get_waiter('instance_terminated')
            waiter.wait(InstanceIds=[instance_id])
            st.success("Instance terminated.")
        except Exception as e:
            st.error(f"Termination Error: {e}")

    action = st.radio("Action", ["Launch Instance", "Terminate Instance"])

    if action == "Launch Instance":
        if st.button("🚀 Launch EC2"):
            instance_id = launch_instance()
            if instance_id:
                st.success(f"Instance Launched: {instance_id}")
                ip = get_public_ip(instance_id)
                if ip:
                    st.info(f"Public IP: {ip}")

    elif action == "Terminate Instance":
        instance_id_to_terminate = st.text_input("Enter Instance ID to Terminate")
        if st.button("🗑 Terminate"):
            terminate_instance(instance_id_to_terminate)

# 8. AWS S3 Uploader
elif menu == "AWS S3 Uploader":
    st.header("📤 AWS S3 File Uploader")

    aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    region = os.getenv("AWS_REGION")
    bucket_name = os.getenv("AWS_BUCKET_NAME")

    uploaded_file = st.file_uploader("📁 Choose a file to upload to S3")
    if uploaded_file is not None:
        if st.button("🚀 Upload to S3"):
            try:
                s3 = boto3.client("s3", 
                                 aws_access_key_id=aws_access_key,
                                 aws_secret_access_key=aws_secret_key, 
                                 region_name=region)
                s3.upload_fileobj(uploaded_file, bucket_name, uploaded_file.name)
                st.success(f"✅ File '{uploaded_file.name}' uploaded successfully to bucket '{bucket_name}'")
            except ClientError as e:
                st.error(f"❌ Error uploading file: {e}")

# 9. AWS S3 Uploader (Simple)
elif menu == "AWS S3 Uploader (Simple)":
    st.header("📤 Upload Files to AWS S3 Bucket (Simple)")

    aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    region = os.getenv("AWS_REGION")
    bucket_name = os.getenv("AWS_BUCKET_NAME")

    uploaded_file = st.file_uploader("📁 Choose a file to upload to S3")
    if uploaded_file is not None:
        if st.button("🚀 Upload to S3"):
            try:
                s3 = boto3.client("s3", 
                                 aws_access_key_id=aws_access_key,
                                 aws_secret_access_key=aws_secret_key, 
                                 region_name=region)
                s3.upload_fileobj(uploaded_file, bucket_name, uploaded_file.name)
                st.success(f"✅ File '{uploaded_file.name}' uploaded successfully to '{bucket_name}'")
            except ClientError as e:
                st.error(f"❌ Error uploading file: {e}")

# 10. Linux SSH Terminal
elif menu == "Linux SSH Terminal":
    st.header("🖥️ SSH Terminal")
    hostname = st.text_input("Host", value="your-ec2-ip")
    port = st.number_input("Port", value=22)
    username = st.text_input("Username", value="ec2-user")
    password = st.text_input("Password", type="password")
    command = st.text_area("Linux Command")

    if st.button("Execute"):
        if not all([hostname, username, password, command]):
            st.warning("Please fill all fields")
        else:
            try:
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                ssh.connect(hostname, port, username, password)
                stdin, stdout, stderr = ssh.exec_command(command)
                result = stdout.read().decode()
                error = stderr.read().decode()
                if result:
                    st.code(result)
                if error:
                    st.error(error)
            except Exception as e:
                st.error(f"Error: {e}")

# 11. AI Student Guider
elif menu == "AI Student Guider":
    st.header("🎓 AI Student Guider")
    openai.api_key = os.getenv("OPENAI_API_KEY")
    user_input = st.text_area("Ask your question:")

    if st.button("Get Answer"):
        if not openai.api_key or not user_input:
            st.warning("Please enter both API key and your question")
        else:
            try:
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful student guide."},
                        {"role": "user", "content": user_input}
                    ]
                )
                st.success(response['choices'][0]['message']['content'])
            except Exception as e:
                st.error(f"OpenAI Error: {e}")

# The rest of your code (Docker Manager, Camera, Location, etc.) remains unchanged...
