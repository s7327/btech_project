import express from "express";
import { spawn } from "child_process";
import path from "path";
import { fileURLToPath } from 'url';
import { dirname } from 'path';

// Get __dirname equivalent in ES modules
const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const router = express.Router();

// Store conversation instances
const conversations = new Map();

router.post("/summarize", async (req, res) => {
    try {
        const { text, sessionId } = req.body;
        
        if (!text || !sessionId) {
            return res.status(400).json({ error: "Missing text or sessionId" });
        }

        const pythonScript = path.join(__dirname, "../utils/gemini_memory.py");
        console.log("Python script path:", pythonScript); // Debug log

        // Determine Python command based on platform
        const pythonCommand = process.platform === "win32" ? "python" : "python3";
        
        // Spawn Python process with proper argument handling
        const pythonProcess = spawn(pythonCommand, [
            pythonScript,
            text.replace(/"/g, '\\"') // Pass text directly as an argument
        ], {
            env: {
                ...process.env,
                PYTHONIOENCODING: 'utf-8'
            }
        });

        let result = "";
        let error = "";

        pythonProcess.stdout.on("data", (data) => {
            result += data.toString();
        });

        pythonProcess.stderr.on("data", (data) => {
            error += data.toString();
            console.error("Python stderr:", data.toString()); // Debug log
        });

        pythonProcess.on("error", (err) => {
            console.error("Failed to start Python process:", err);
            res.status(500).json({ error: "Failed to start analysis process" });
        });

        pythonProcess.on("close", (code) => {
            if (code !== 0) {
                console.error("Python process error:", error);
                return res.status(500).json({ 
                    error: "Failed to process text",
                    details: error
                });
            }
            res.json({ summary: result });
        });
    } catch (err) {
        console.error("Summary route error:", err);
        res.status(500).json({ 
            error: "Failed to process request",
            details: err.message
        });
    }
});

router.post("/question", async (req, res) => {
    try {
        const { question, sessionId } = req.body;
        
        if (!question || !sessionId) {
            return res.status(400).json({ error: "Missing question or sessionId" });
        }

        const pythonScript = path.join(__dirname, "../utils/gemini_memory.py");
        console.log("Python script path:", pythonScript); // Debug log

        // Determine Python command based on platform
        const pythonCommand = process.platform === "win32" ? "python" : "python3";

        // Spawn Python process for question with proper argument handling
        const pythonProcess = spawn(pythonCommand, [
            pythonScript,
            question.replace(/"/g, '\\"') // Pass question directly as an argument
        ], {
            env: {
                ...process.env,
                PYTHONIOENCODING: 'utf-8'
            }
        });

        let result = "";
        let error = "";

        pythonProcess.stdout.on("data", (data) => {
            result += data.toString();
        });

        pythonProcess.stderr.on("data", (data) => {
            error += data.toString();
            console.error("Python stderr:", data.toString()); // Debug log
        });

        pythonProcess.on("error", (err) => {
            console.error("Failed to start Python process:", err);
            res.status(500).json({ error: "Failed to start question processing" });
        });

        pythonProcess.on("close", (code) => {
            if (code !== 0) {
                console.error("Python process error:", error);
                return res.status(500).json({ 
                    error: "Failed to process question",
                    details: error
                });
            }
            res.json({ answer: result });
        });
    } catch (err) {
        console.error("Question route error:", err);
        res.status(500).json({ 
            error: "Failed to process request",
            details: err.message
        });
    }
});

export default router;