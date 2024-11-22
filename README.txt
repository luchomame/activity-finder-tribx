DESCRIPTION
------------

The UI allows users to interact with the application, while the server API manages data processing in the backend. The database setup is also in the following instructions.

INSTALLATION
------------

Database Setup
--------------
Since the database file is too large, you will need to manually download it from the drive and move it to the Server API folder.

UI Setup
--------

Follow these steps to set up and run the UI:

1. Prerequisites

   Ensure you have Node.js installed on your machine. You can download it from nodejs.org.

2. Clone the Repository

   Clone the project repository to your local machine.

3. Navigate to the UI Folder
   cd ui

4. Install Dependencies
   npm install


API Server Setup
To install the necessary server API packages:

1. Navigate to the "Server API" folder:
   cd "Server API"

2. Install the required packages using pip:
   pip install -r requirements.txt



UI AND API SERVER STARTUP 
-------------------------

Once both the UI and server API pre-req are set up, you can run the complete application by:

1. Download the db file from https://drive.google.com/file/d/1xoS8_fedUbIz6OCM7l_0YdMumxuj3nXg/view , unzip it, and place the extracted file (events_data.db) into the Server API folder.

2. cd to directory "Server API" : Start the server API by executing `python app.py`.

3. cd to directory "ui": Run the UI with `npm run dev`.


URL ACCESS
-----------
After both the UI and API server are running, you should be able to access the UI in your browser to interact with the application.
URL :  http://localhost:5173/ 

By default we scan 100 miles on certain latitude and longitude combination. Click on blue dots to see event details.



ADDITIONAL BACKEND COMPONENTS 
-----------------------------
These components are executed prior to the packaging of the demo and data files. To explore the details of the data and NLP work, follow the instructions below.

Running Data Server Pipeline : 
Refer jupyter notebook : setup_dataserver_db_interface.ipynb

Running NLP and Model : 
Refer Jupyter note book : nlp_multilabel_class_model.ipynb
