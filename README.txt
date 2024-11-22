DESCRIPTION

 The UI allows users to interact with the application, while the server API manages data processing in the backend. The database setup is also in the following instructions.

INSTALLATION

Database Setup
Since the database file is too large, you will need to manually download it from the drive and move it to the Server API folder.

UI Setup

Follow these steps to set up and run the UI:

1. Prerequisites

   Ensure you have Node.js installed on your machine. You can download it from nodejs.org.

2. Clone the Repository

   Clone the project repository to your local machine.

3. Navigate to the UI Folder
   cd ui

4. Install Dependencies
   npm install

5. Run Locally
   npm run dev

API Server Setup
To install the necessary server API packages:

1. Navigate to the server_api folder:
   cd server_api

2. Install the required packages using pip:
   pip install -r requirements.txt



EXECUTION

Once both the UI and server API are set up, you can run the complete application by:

1. Download the db file from https://drive.google.com/file/d/1xoS8_fedUbIz6OCM7l_0YdMumxuj3nXg/view , unzip it, and place the extracted file (events_data.db) into the Server API folder.

2. Starting the server API by executing the appropriate script (e.g., python app.py).

3. Running the UI with npm run dev as described above.

After both the UI and API server are running, you should be able to access the UI in your browser to interact with the application.