import express from "express";
import multer from "multer";
import fs from "fs";
import path from "path";
import dotenv from "dotenv";
import { GoogleGenerativeAI } from "@google/generative-ai";
import sanitizeHtml from "sanitize-html";
import pdfParse from "pdf-parse";
import mammoth from "mammoth"; // For .docx processing
import xlsx from "xlsx"; // For Excel processing
import { parse as csvParse } from "csv-parse"; // For CSV processing

dotenv.config();

const router = express.Router();
const upload = multer({ dest: "uploads/" });

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);

const VISION_MODEL = "gemini-2.5-pro";
const TEXT_MODEL = "gemini-2.5-flash";

// File type templates and handlers
const fileTemplates = {
  pdf: {
    type: "medical-report",
    extensions: [".pdf"],
    description: "Medical PDF Report Analysis",
    prompt: `You Are An Expert In Clinical Report Evaluation. Analyze The Uploaded **PDF Health Report** And Return Details In This Format:

📌 **Patient Metadata**
🔹 Personal Information:
• Patient Name
• Age / Sex
• Report Date
• Report Type

📌 **Report Summary**
🔹 Key Tests & Values:
• Hemoglobin
• WBC Count
• Glucose Levels
• Other Relevant Parameters

🔹 Abnormal Findings:
• List Each Abnormal Value
• Include Reference Ranges
• Note Any Critical Values

📌 **Doctor's Impression**
🔹 Clinical Assessment:
• Primary Diagnosis
• Secondary Findings
• Urgent Remarks

📌 **Recommendations**
🔹 Follow-up Actions:
• Further Tests (If Needed)
• Lifestyle Modifications
• Clinical Suggestions

_Do not generate fake data if not available._`,
    handler: async (file) => {
      const fileBuffer = await fs.promises.readFile(file.path);
      const data = await pdfParse(fileBuffer);
      return data.text;
    }
  },
  
  word: {
    type: "medical-report",
    extensions: [".doc", ".docx"],
    description: "Medical Word Document Analysis",
    prompt: `You Are An Expert In Clinical Report Evaluation. Analyze The Uploaded **Medical Document** And Return Details In This Format:

**1.  Patient Metadata**
• Patient Name
• Age / Sex
• Report Date
• Report Type

**2.  Report Summary**
• Key Findings And Observations
• Test Results (If Present)
• Abnormal Values And Comparisons

**3.  Clinical Assessment**
• Primary Diagnosis
• Secondary Conditions
• Urgency Level

**4.  Recommendations**
• Treatment Plan
• Follow-Up Schedule
• Lifestyle Modifications

_Do not generate fake data if not available._`,
    handler: async (file) => {
      const result = await mammoth.extractRawText({ path: file.path });
      return result.value;
    }
  },

  image: {
    type: "medical-image",
    extensions: [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".svg"],
    description: "Medical Image Analysis",
    prompt: `You Are A Clinical AI Assistant Trained To Interpret **Medical Imaging**, Including MRI, CT, PET, And X-Ray.

📌 **Patient & Study Metadata**
🔹 Patient Information:
• Age / Sex
• Study Date (If Visible)

🔹 Imaging Details:
• Modality: MRI / CT / X-Ray / PET
• Body Region
• Imaging Sequence / Technique

📌 **Clinical Context**
🔹 Study Indication:
• Reason For Scan (If Visible Or Inferable)
• Relevant Clinical History

📌 **Imaging Findings**
🔹 Primary Observations:
• General Impression
• Primary Findings

🔹 Detailed Analysis:
• Lesions / Abnormalities:
  • Location
  • Size
  • Description
• Mass Effect / Edema
• Contrast Enhancement (If Any)

📌 **Conclusion**
🔹 Assessment:
• Final Impression
• Urgency Level

📌 **Recommendations**
🔹 Next Steps:
• Follow-Up Actions
• Specialist Consultation (If Needed)

_If image is blurry or unclear, respond with: "Unable to determine due to image quality."_`,
    handler: async (file) => {
      const imageBuffer = await fs.promises.readFile(file.path);
      return imageBuffer.toString("base64");
    }
  },

  csv: {
    type: "medical-data",
    extensions: [".csv"],
    description: "Medical Data Analysis",
    prompt: `You Are An Expert In Analyzing Medical Data. Review This CSV Data And Provide Insights In This Format:

**1.  Dataset Overview**
• Total Records
• Time Period
• Data Categories

**2.  Key Metrics**
• Statistical Summary
• Notable Patterns
• Outliers Or Anomalies

**3.  Clinical Relevance**
• Health Indicators
• Risk Factors
• Trend Analysis

**4.  Recommendations**
• Further Analysis Needed
• Clinical Implications
• Data Quality Notes

_Do not generate fake data if not available._`,
    handler: async (file) => {
      const fileContent = await fs.promises.readFile(file.path, 'utf-8');
      return new Promise((resolve, reject) => {
        csvParse(fileContent, { columns: true }, (err, data) => {
          if (err) reject(err);
          resolve(JSON.stringify(data, null, 2));
        });
      });
    }
  },

  excel: {
    type: "medical-data",
    extensions: [".xls", ".xlsx"],
    description: "Medical Spreadsheet Analysis",
    prompt: `Analyze This Excel File And Provide A Structured Summary:

**1.  File Overview**
• Sheet Count And Names
• Data Categories
• Date Range

**2.  Content Analysis**
• Key Data Points
• Statistical Summary
• Notable Patterns

**3.  Data Quality**
• Data Completeness
• Data Consistency
• Data Anomalies

**4.  Insights**
• Key Findings
• Recommendations
• Additional Analysis Needed`,
    handler: async (file) => {
      const workbook = xlsx.readFile(file.path);
      return JSON.stringify(workbook.SheetNames.map(name => ({
        sheet: name,
        data: xlsx.utils.sheet_to_json(workbook.Sheets[name])
      })), null, 2);
    }
  },

  presentation: {
    type: "document",
    extensions: [".ppt", ".pptx"],
    description: "Presentation Analysis",
    prompt: `Analyze This Presentation And Provide A Structured Summary:

**1.  Document Overview**
• Total Slides
• Presentation Structure
• Main Themes

**2.  Content Analysis**
• Key Topics
• Visual Elements
• Data Presentation

**3.  Key Findings**
• Main Points
• Supporting Evidence
• Conclusions

**4.  Quality Assessment**
• Content Clarity
• Content Completeness
• Areas For Improvement`,
    handler: async (file) => {
      // Stub: Future implementation for PPT parsing
      return "PowerPoint analysis not yet implemented";
    }
  },

  text: {
    type: "document",
    extensions: [".txt", ".md", ".rtf"],
    description: "Text Document Analysis",
    prompt: `Analyze This Text Document And Provide A Structured Summary:

**1.  Document Overview**
• Content Type
• Document Length
• Document Structure

**2.  Content Analysis**
• Main Topics
• Key Points
• Supporting Details

**3.  Context**
• Document Purpose
• Target Audience
• Technical Level

**4.  Quality Assessment**
• Content Clarity
• Content Completeness
• Recommendations`,
    handler: async (file) => {
      const content = await fs.promises.readFile(file.path, 'utf-8');
      return content;
    }
  },

  audio: {
    type: "media",
    extensions: [".mp3", ".wav", ".ogg"],
    description: "Audio Analysis",
    prompt: `Analyze This Audio File And Provide Insights:

**1.  Audio Metadata**
• Audio Duration
• Audio Format
• Quality Metrics

**2.  Content Analysis**
• Content Type
• Key Segments
• Notable Elements

**3.  Technical Assessment**
• Audio Quality
• Audio Clarity
• Issues Identified

**4.  Recommendations**
• Improvement Suggestions
• Usage Considerations`,
    handler: async (file) => {
      // Stub: Future implementation for audio analysis
      return "Audio analysis not yet implemented";
    }
  },

  video: {
    type: "media",
    extensions: [".mp4", ".avi", ".mov", ".mkv"],
    description: "Video Analysis",
    prompt: `Analyze This Video File And Provide Insights:

**1.  Video Metadata**
• Video Duration
• Video Resolution
• Video Format

**2.  Content Analysis**
• Visual Elements
• Audio Elements
• Key Scenes/Segments

**3.  Technical Assessment**
• Video Quality
• Audio Quality
• Issues Identified

**4.  Recommendations**
• Quality Improvements
• Usage Considerations`,
    handler: async (file) => {
      // Stub: Future implementation for video analysis
      return "Video analysis not yet implemented";
    }
  }
};

//  Prompt generator
const getPromptForFile = (fileType) => {
  const template = fileTemplates[fileType];
  if (!template) {
    return fileTemplates.text.prompt; // Default to text analysis if type not found
  }
  return template.prompt;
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
      
      // Find the matching template for the file extension
      const fileType = Object.keys(fileTemplates).find(type => 
        fileTemplates[type].extensions.includes(ext)
      ) || "text"; // Default to text if no matching template

      const template = fileTemplates[fileType];
      const systemPrompt = template.prompt;

      try {
        // Process file using template handler
        const fileContent = await template.handler(file);

        // For image types, use vision model
        if (template.type === "medical-image") {
          const mimeType = ext === ".jpg" || ext === ".jpeg" 
            ? "image/jpeg" 
            : ext === ".png" 
              ? "image/png" 
              : "image/bmp";

          const model = genAI.getGenerativeModel({ model: VISION_MODEL });
          const result = await model.generateContent({
            contents: [{
              parts: [
                { 
                  inlineData: {
                    mimeType,
                    data: fileContent // Handler returns base64 for images
                  }
                },
                {
                  text: `${systemPrompt}\n\n${query}`
                }
              ]
            }],
            generationConfig: { temperature: 0 }
          });

          resultText = (await result.response).text();
        } 
        // For all other types, use text model
        else {
          const model = genAI.getGenerativeModel({ model: TEXT_MODEL });
          const result = await model.generateContent({
            contents: [{
              parts: [{
                text: `${systemPrompt}\n\nHere is the content:\n${fileContent}`
              }]
            }],
            generationConfig: { temperature: 0 }
          });

          resultText = (await result.response).text();
        }
      } catch (processError) {
        console.error(`Error processing ${fileType} file:`, processError);
        resultText = `Error: Could not process ${template.description}. ${processError.message}`;
      }

      // 🧹 Clean up uploaded file
      await fs.promises.unlink(filePath);
    }

    //  Text-only Query
    else {
      const systemPrompt = fileTemplates.text.prompt;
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
    // Remove any content after the Recommendations section
    let cleanedText = resultText;
    const recommendationsEnd = resultText.toLowerCase().lastIndexOf("recommendations");
    if (recommendationsEnd !== -1) {
        // Find the next section after recommendations (if any) and cut it off
        const nextSection = resultText.indexOf("\n\n", recommendationsEnd + 14);
        if (nextSection !== -1) {
            cleanedText = resultText.substring(0, nextSection);
        }
    }

    const formattedResponse = cleanedText
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      .replace(/\*/g, "•") // Convert any remaining asterisks to bullet points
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
    console.error("Analysis error:", err);
    res.status(500).json({ error: "Failed to analyze file." });
  }
});

export default router;
