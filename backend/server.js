const express=require('express');
const dotenv=require('dotenv');
const path = require('path');

dotenv.config({
    path: path.resolve(__dirname, '../../.env')
});

console.log("MONGO_URI exists:", !!process.env.MONGO_URI);

const connectDB = require('./config/db');
const userRoutes=require('./Routes/userRoutes')
const {notFound ,errorHandler}= require('./Middleware/errorMiddleware')
const cors = require("cors");
const chatRoutes=require('./Routes/chatRoutes')
const messageRoutes=require('./Routes/messageRoutes')
connectDB();

const app= express();
app.use(express.json())
app.use(cors({
  origin: ['http://localhost:5173', 'https://talksenior-1.onrender.com'] 
}));

app.get('/',(req,res)=>{
    res.send("API is running");
});

app.use('/api/user',userRoutes);
app.use('/api/chat',chatRoutes);
app.use('/api/message',messageRoutes);
app.use(notFound);
app.use(errorHandler);

const port=process.env.PORT || 5000;
const server=app.listen(port,()=>{
    console.log(`Serving on port http://localhost:${port}`);
});

const io= require('socket.io')(server,{
    pingTimeout:60000,
    cors:{
        origin: ["http://localhost:5173","https://talksenior-1.onrender.com"],
    },
});

io.on("connection",(socket)=>{
    console.log("connected to socket.io");

socket.on("setup", (userData) => {
    socket.join(userData._id);
    socket.emit("connected");
});

socket.on("join chat", (room) => {
    socket.join(room);
    console.log("User Joined Room: " + room);
  });
//socket.on("typing", (room) => socket.in(room).emit("typing"));
//socket.on("stop typing", (room) => socket.in(room).emit("stop typing"));

socket.on("typing", (room) => {
  socket.in(room).emit("typing", room);
});
socket.on("stop typing", (room) => {
  socket.in(room).emit("stop typing", room);
});

/*
socket.on("new message", (newMessageRecieved) => {
    var chat = newMessageRecieved.chat;

    if (!chat.users) return console.log("chat.users not defined");

    chat.users.forEach((user) => {
      if (user._id == newMessageRecieved.sender._id) return;

      socket.to(user._id).emit("message recieved", newMessageRecieved);
    });
  });
*/
socket.on("new message", (newMessageRecieved) => {
  const chat = newMessageRecieved.chat;
  console.log("🔥 SERVER got new message", newMessageRecieved);

  if (!chat?._id) return console.log("chat._id not defined");
  // broadcast to everyone in that chat room except sender
  console.log("📤 SERVER emitting to room:", chat._id);
  socket.to(chat._id).emit("message recieved", newMessageRecieved);
});

socket.on("mark read", ({ chatId, userId }) => {
  socket.to(chatId).emit("messages read", { chatId, userId });
});

socket.on("disconnect", () => {
  console.log("USER DISCONNECTED");
});
})