import express from "express";
import multer from "multer";
import fs from "fs";
import path from "path";
import dotenv from "dotenv";
import { GoogleGenerativeAI } from "@google/generative-ai";
import sanitizeHtml from "sanitize-html";
import pdfParse from "pdf-parse";

dotenv.config();

const router = express.Router();
const upload = multer({ dest: "uploads/" });

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);

const VISION_MODEL = "gemini-2.5-pro";
const TEXT_MODEL = "gemini-2.5-flash";

//  Prompt generator
const getPromptForFile = (fileType) => {
  if (fileType === "pdf") {
    return `
You are an expert in clinical report evaluation. Analyze the uploaded **PDF health report** and return details in this format:

**1.  Patient Metadata**
- Patient Name:
- Age / Sex:
- Report Date:
- Report Type:

**2.  Report Summary**
- Key tests & values (e.g., Hemoglobin, WBC, Glucose, etc.)
- Abnormal findings with range comparisons

**3.  Doctor's Impression**
- Diagnosis summary
- Urgent remarks

**4.  Recommendations**
- Further tests (if needed)
- Lifestyle or clinical suggestions

_Do not generate fake data if not available._
    `;
  } else {
    return `
You are a clinical AI assistant trained to interpret **radiology imaging reports**, including MRI, CT, PET, and X-ray.

Analyze the uploaded **medical image** and summarize using this format:

**1.  Patient & Study Metadata**
- Age / Sex:
- Study Date (if visible):
- Modality: MRI / CT / X-ray / PET
- Body Region:
- Imaging Sequence / Technique:

**2.  Clinical Indication**
- Reason for scan (if visible or inferable)

**3. Imaging Findings**
- General Impression:
- Lesions / Abnormalities:
  - Location, Size, Description
- Mass Effect / Edema:
- Contrast Enhancement (if any):

**4.  Conclusion**
- Final impression
- Urgency

**5.  Recommendations**
- Follow-up actions or specialist consultation

_If image is blurry or unclear, respond with: "Unable to determine due to image quality."_
    `;
  }
};

// 📤 File Upload & Analysis Route
router.post("/", upload.single("file"), async (req, res) => {
  try {
    const query = req.body.query || "Analyze this file.";
    const file = req.file;
    let resultText = "";

    if (file) {
      const filePath = path.resolve(file.path);
      const ext = path.extname(file.originalname).toLowerCase();

      const mimeType =
        ext === ".jpg" || ext === ".jpeg"
          ? "image/jpeg"
          : ext === ".png"
          ? "image/png"
          : null;

      const fileType = ext === ".pdf" ? "pdf" : "image";
      const systemPrompt = getPromptForFile(fileType);

      //  Image Analysis
      if (mimeType) {
        const imageBuffer = await fs.promises.readFile(filePath);
        const base64Image = imageBuffer.toString("base64");

        const model = genAI.getGenerativeModel({ model: VISION_MODEL });
        const result = await model.generateContent({
          contents: [
            {
              parts: [
                {
                  inlineData: {
                    mimeType: mimeType,
                    data: base64Image,
                  },
                },
                {
                  text: `${systemPrompt}\n\n${query}`,
                },
              ],
            },
          ],
          generationConfig: { temperature: 0 },
        });

        resultText = (await result.response).text();
      }

      //  PDF Analysis
      else if (ext === ".pdf") {
        const fileBuffer = await fs.promises.readFile(filePath);
        const data = await pdfParse(fileBuffer);
        const fileText = data.text;

        const model = genAI.getGenerativeModel({ model: TEXT_MODEL });
        const result = await model.generateContent({
          contents: [
            {
              parts: [
                {
                  text: `${systemPrompt}\n\nHere is the report content:\n${fileText}`,
                },
              ],
            },
          ],
          generationConfig: { temperature: 0 },
        });

        resultText = (await result.response).text();
      }

      // 🧹 Clean up uploaded file
      await fs.promises.unlink(filePath);
    }

    //  Text-only Query
    else {
      const systemPrompt = getPromptForFile("text");
      const model = genAI.getGenerativeModel({ model: TEXT_MODEL });
      const result = await model.generateContent({
        contents: [
          {
            parts: [
              {
                text: `${systemPrompt}\n\n${query}`,
              },
            ],
          },
        ],
        generationConfig: { temperature: 0 },
      });

      resultText = (await result.response).text();
    }

    //  Clean and convert markdown to safe HTML
    const formattedResponse = resultText
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      .replace(/\n\n/g, "<br><br>")
      .replace(/\n/g, "<br>");

    const safeHtml = sanitizeHtml(formattedResponse, {
      allowedTags: sanitizeHtml.defaults.allowedTags.concat(["img", "br"]),
      allowedAttributes: {
        "*": ["style"],
      },
    });

    res.json({ response: safeHtml });
  } catch (err) {
    console.error("Gemini error:", err);
    res.status(500).json({ error: "Failed to analyze using Gemini." });
  }
});

export default router;
