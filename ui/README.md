# Getting Started with the UI

Follow these steps to set up and run the project:

---

## Prerequisites

1. Ensure you have **Node.js** installed on your machine. You can download it from [nodejs.org](https://nodejs.org/).

---

## Steps to Run the UI

1. **Clone the Repository**

   - Clone the project repository to your local machine.

2. **CD into ui folder**

3. **Install dependencies**

   - npm install

4. **Run locally**
   - npm run dev

---

# DuckDB

0. **Split File**

   - not needed since file is already split. but for visibility
   - split -b 500M events_data.db

1. **checksums**

   - sha256sum events_data.db

2. **cat it back**

   - cat db_chunk\* > recovered.db

3. **checksums compare**
   - sha256sum recovered.db
