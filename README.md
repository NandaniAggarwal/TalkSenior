# 🧑‍🎓 TalkSenior – Peer Mentorship Platform for Students
 
> A full-stack web platform for academic mentorship and peer guidance among IGDTUW students.
 
---
 
## 🚀 Features
 
- 🔍 **AI-Based Mentor Recommendations**  
  Search a topic (e.g., DSA) and get up to 3 users whose skills best match it.
 
- 🤝 **Everyone Can Guide**  
  No fixed junior or senior roles. Any user can list the topics they can help with.
 
- 💬 **Real-Time Messaging**  
  One-to-one and group conversations built with Socket.io.
 
- 🔐 **Secure Authentication**  
  User registration and login with hashed passwords (bcrypt).
 
---
 
## 🛠️ Tech Stack
 
- **Frontend:** React  
- **Backend:** Node.js, Express.js  
- **Database:** MongoDB, Mongoose  
- **AI Service:** Python, FastAPI, TensorFlow/Keras, Sentence Transformers  
- **Real-Time:** Socket.io
 
---
 
## 📸 Screenshots
 
| Home Page | Chat Interface |
|-----------|----------------|
| ![image](https://github.com/user-attachments/assets/d8a5f4ce-c026-48e2-8dd1-3ac33ac9df0f) | ![image](https://github.com/user-attachments/assets/cbcdb527-5149-435d-87b6-6981a4aa773d) |
 
---
 
## 🧠 How the Recommendation Works
 
```
Search "dsa" → Node.js backend → Python AI service → Top 3 users
```
 
1. Common short forms are expanded (`dsa` → `data structures and algorithms`).
2. `all-MiniLM-L6-v2` converts the search and each `canGuide` skill into embeddings.
3. A trained neural network (ANN) scores how related they are, from 0 to 1.
4. A user's score is their best-matching skill. Exact matches score 1.
5. Up to 3 users above the minimum score are returned.
 
### Model Results
 
Tested on 54 synthetic topic pairs:
 
| Model | Accuracy | F1 Score |
|-------|----------|----------|
| ANN | 75.9% | 0.755 |
| Cosine similarity (baseline) | 70.4% | 0.724 |
 
**Limitations:** the training data is synthetic, and the test uses the same topic words as training. Real-world performance has not been measured yet.
 
---
 
## ⚙️ Run Locally
 
Create your `.env` file with your database URL and secret keys first.
 
**1. AI service** (Windows)
 
```bash
cd ai-service
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --port 8000
```
 
**2. Backend** (new terminal, project root)
 
```bash
npm install
node backend/server.js
```
 
**3. Frontend** (new terminal)
 
```bash
cd talksenior
npm install
npm run dev
```
 
---
 
## 🔮 Future Improvements
 
- Train on real user clicks and feedback
- Add more topics to the training data
