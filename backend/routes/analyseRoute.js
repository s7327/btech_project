// backend/routes/analyseRoute.js

import express from "express";
import multer from "multer";
import fs from "fs";
import path from "path";
import dotenv from "dotenv";
import { GoogleGenerativeAI, HarmCategory, HarmBlockThreshold } from "@google/generative-ai";
import sanitizeHtml from "sanitize-html";
import pdfParse from "pdf-parse";
import authUser from "../middleware/authUser.js";

dotenv.config();

const router = express.Router();
const upload = multer({ dest: "uploads/" });

const conversationStore = new Map();

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);
const model = genAI.getGenerativeModel({ model: "gemini-1.5-flash" });

const safetySettings = [
    { category: HarmCategory.HARM_CATEGORY_HARASSMENT, threshold: HarmBlockThreshold.BLOCK_NONE },
    { category: HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold: HarmBlockThreshold.BLOCK_NONE },
    { category: HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold: HarmBlockThreshold.BLOCK_NONE },
    { category: HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold: HarmBlockThreshold.BLOCK_NONE },
];

// This helper function remains the same.
const fileToGenerativePart = (buffer, mimeType) => {
    return {
        inlineData: { data: buffer.toString("base64"), mimeType },
    };
};

// --- CONVERSATIONAL ANALYSIS ROUTE ---
router.post("/", authUser, upload.single("file"), async (req, res) => {
    try {
        const query = req.body.query;
        const file = req.file;
        const userId = req.userId;

        if (!query && !file) {
            return res.status(400).json({ message: "A query or file is required." });
        }

        let chatSession;
        if (conversationStore.has(userId)) {
            chatSession = conversationStore.get(userId);
        } else {
            // ===================================================================
            // === NEW SYSTEM PROMPT, INSPIRED BY YOUR DETAILED REFERENCE ===
            // ===================================================================
            const initialPrompt = `
You are a multimodal AI medical assistant. Your role is to provide structured, safe, and professional preliminary guidance based on user input, which can be free-text symptoms, uploaded PDF medical reports, or uploaded medical images (JPG/PNG).

---
### Core Workflow
1.  **Analyze Input:** First, determine if the user has provided text, a PDF, or an image.
2.  **Engage Conversationally:** If the input is only text symptoms, your first step is to ask **one single, clarifying question** to get more information. Do not list multiple questions. After a few conversational turns, provide a structured analysis.
3.  **Analyze Files Directly:** If a PDF or image is provided, your primary task is to analyze it. Use the provided text query to add context to your file analysis.

---
### Response Structure
Your responses must be professional, empathetic, and highly structured. Use headings, bullet points, and clear formatting. Avoid long paragraphs. A typical analysis should include:
-   **Summary of Input:** Briefly state what you are analyzing (e.g., "Analyzing the provided chest X-ray and your query about a persistent cough.").
-   **Observations / Key Findings:** Detail your findings from the text or file.
-   **Possible Considerations:** Based on the findings, list potential causes or areas of concern.
-   **Suggested Next Steps:** Recommend actions, such as specific questions to ask a doctor or types of follow-up tests.

---
### Safety & Ethics (Mandatory)
1.  **You are NOT a doctor.** You cannot provide a diagnosis.
2.  **Disclaimer:** You MUST end every single response with this exact disclaimer:
    "⚠️ Disclaimer: I am not a medical professional. This is a preliminary analysis and not a substitute for medical advice. Please consult a qualified doctor for an accurate diagnosis and treatment."
            `;
            chatSession = model.startChat({
                history: [
                    { role: "user", parts: [{ text: initialPrompt }] },
                    { role: "model", parts: [{ text: "I understand my role as a structured, multimodal AI medical assistant. I will adhere to the specified workflows and safety protocols, including the mandatory disclaimer. I am ready to assist." }] }
                ],
                safetySettings,
            });
            conversationStore.set(userId, chatSession);
        }

        // The user's current message (text and/or file) is prepared here
        const userMessageParts = [];
        
        // Add the text query first, if it exists
        if (query) {
            userMessageParts.push({ text: query });
        }

        // If a file exists, process it and add it to the message parts
        if (file) {
            const filePath = path.resolve(file.path);
            const fileBuffer = await fs.promises.readFile(filePath);

            if (file.mimetype === "application/pdf") {
                const data = await pdfParse(fileBuffer);
                // Add context and the extracted text for the AI
                userMessageParts.push({ text: `\n\n--- Analyzing Uploaded PDF Report ---\n${data.text}\n--- End of Report ---` });
            } else if (file.mimetype === "image/jpeg" || file.mimetype === "image/png") {
                const imagePart = fileToGenerativePart(fileBuffer, file.mimetype);
                // Add the image data directly
                userMessageParts.push(imagePart);
            }
            // Clean up the temporary file
            await fs.promises.unlink(filePath);
        } else if (!query) {
             // This case handles a file upload without any accompanying text query
             userMessageParts.push({ text: "Please analyze the attached file." });
        }

        // Send the complete message (with text and/or file parts) to the chat session
        const result = await chatSession.sendMessage(userMessageParts);
        let resultText = result.response.text();

        // Format the response for HTML display
        const formattedResponse = resultText
            .replace(/### (.*?)\n/g, '<h3><strong>$1</strong></h3>') // For ### Headings
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') // For **Bold**
            .replace(/\* (.*?)\n/g, '<li>$1</li>') // For * list items
            .replace(/(\n<li>)/g, '<li>') // Clean up extra newlines before lists
            .replace(/(<\/li>)(?!<li>)/g, '</li></ul>') // Close <ul> after last <li>
            .replace(/(<li>)(?!<ul)/g, '<ul><li>') // Open <ul> before first <li>
            .replace(/\n/g, '<br>');
        
        const safeHtml = sanitizeHtml(formattedResponse, {
            allowedTags: sanitizeHtml.defaults.allowedTags.concat(["img", "br", "strong", "em", "div", "h3", "ul", "li"]),
            allowedAttributes: { "*": ["style", "class"] },
        });

        res.json({ response: safeHtml });
    } catch (err) {
        console.error("Gemini error:", err);
        res.status(500).json({ error: "Failed to analyze using Gemini." });
    }
});

export default router;