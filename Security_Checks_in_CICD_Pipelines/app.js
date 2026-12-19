// Import the Express module
const express = require('express');

// Create an Express application
const app = express();

// Configure the server port
const PORT = process.env.PORT || process.argv[2] || 3000;

// Middleware to parse JSON requests
app.use(express.json());

// Define the GET route
app.get('/', (req, res) => {
    res.send('Hello, World! This is a sample Node.js app.');
});

// Define the POST route
app.post('/data', (req, res) => {
    const userData = req.body;

    res.json({
        message: 'Data received successfully!',
        data: userData
    });
});

// Start the Express server
app.listen(PORT, () => {
    console.log(`Server is running on http://localhost:${PORT}`);
});