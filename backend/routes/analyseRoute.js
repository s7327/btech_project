import express from "express";
import multer from "multer";
import fs from "fs";
import path from "path";
import dotenv from "dotenv";
import { GoogleGenerativeAI } from "@google/generative-ai";
import sanitizeHtml from "sanitize-html";
import pdfParse from "pdf-parse";
import axios from "axios";
import FormData from "form-data";

dotenv.config();

const router = express.Router();
const upload = multer({ dest: "uploads/" });

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);

const VISION_MODEL = "gemini-2.5-pro";
const TEXT_MODEL = "gemini-2.5-flash";

// Lab visualization service URL
const LAB_VISUALIZATION_SERVICE_URL = process.env.LAB_VISUALIZATION_SERVICE_URL || "http://localhost:5001";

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

// Function to extract lab data from Gemini analysis text
const extractLabDataFromGeminiText = (geminiText) => {
  const labData = {};
  
  // Known reference ranges - ordered from most specific to least specific
  const referenceRanges = {
    // Specific absolute counts
    "ABSOLUTE NEUTROPHIL COUNT": [2.0, 7.0],
    "ABSOLUTE LYMPHOCYTES COUNT": [1.0, 4.0], 
    "ABSOLUTE LYMPHOCYTE COUNT": [1.0, 4.0],
    "ABSOLUTE EOSINOPHIL COUNT": [0.02, 0.5],
    "ABSOLUTE EOSINIPHIL COUNT": [0.02, 0.5],
    "ABSOLUTE MONOCYTE COUNT": [0.2, 1.0],
    "ABSOLUTE MONOCYTES COUNT": [0.2, 1.0],
    "ABSOLUTE BASOPHIL COUNT": [0.01, 0.1],
    "ABSOLUTE BASOPHILS COUNT": [0.01, 0.1],
    
    // Platelet related
    "PLATELET COUNT": [150.0, 450.0],
    "PLATELETS": [150.0, 450.0],
    "MPV": [7.5, 11.5],
    "MEAN PLATELET VOLUME": [7.5, 11.5],
    
    // Blood cells
    "HEMOGLOBIN": [13.0, 17.0], "HB": [13.0, 17.0],
    "RBC COUNT": [4.5, 5.5], "RBC": [4.5, 5.5],
    "HEMATOCRIT": [41.0, 50.0], "HCT": [41.0, 50.0], "PCV": [41.0, 50.0],
    "HCT/ PCV": [41.0, 50.0],
    
    // Cell indices  
    "MCV": [80.0, 100.0], "MCH": [27.0, 33.0], "MCHC": [32.0, 36.0],
    "RDW": [11.5, 14.5],
    
    // White blood cells
    "TLC": [4.0, 11.0], "WBC": [4.0, 11.0],
    "TOTAL LEUKOCYTE COUNT": [4.0, 11.0],
    "NEUTROPHILS": [50.0, 70.0], "LYMPHOCYTES": [20.0, 40.0],
    "EOSINOPHILS": [1.0, 6.0], "MONOCYTES": [2.0, 8.0],
    "BASOPHILS": [0.0, 2.0],
    
    // Urine
    "PH URINE": [5.5, 8.0], "URINE PH": [5.5, 8.0],
    "SPECIFIC GRAVITY": [1.005, 1.030]
  };
  
  // Pattern to extract lab values from Gemini text like "* Hb (HEMOGLOBIN): 14.90 g/dl"
  const patterns = [
    /\*\s*([A-Za-z][A-Za-z0-9\s\(\)\/\-\.]+?):\s*([\d\.]+)\s*[gμLdlfLpg/%]*/g,
    /([A-Za-z][A-Za-z0-9\s\(\)\/\-\.]+?):\s*([\d\.]+)\s*[gμLdlfLpg/%]*/g
  ];
  
  patterns.forEach(pattern => {
    let match;
    while ((match = pattern.exec(geminiText)) !== null) {
      try {
        let testName = match[1].trim().toUpperCase();
        const value = parseFloat(match[2]);
        
        // Clean up test name
        testName = testName.replace(/\([^)]*\)/g, '').trim();
        testName = testName.replace(/\s+/g, ' ');
        
        // Find matching reference range - try exact match first, then partial
        let refRange = null;
        
        // 1. Try exact match
        if (referenceRanges[testName]) {
          refRange = referenceRanges[testName];
        } 
        // 2. Try partial matches (more specific first)
        else {
          for (const [knownTest, range] of Object.entries(referenceRanges)) {
            if (testName === knownTest || 
                (testName.includes(knownTest) && knownTest.length > 3) ||
                (knownTest.includes(testName) && testName.length > 3)) {
              refRange = range;
              break;
            }
          }
        }
        
        if (refRange && value > 0 && value < 10000) {
          console.log(`✅ Matched: ${testName} = ${value} (${refRange[0]}-${refRange[1]})`);
          labData[testName] = {
            value: value,
            referenceRange: refRange
          };
        } else if (value > 0 && value < 10000) {
          console.log(`❌ No range for: ${testName} = ${value}`);
        }
      } catch (e) {
        // Skip invalid matches
      }
    }
  });
  
  return labData;
};

// Function to create visualization from extracted lab data
const createVisualizationFromLabData = async (labData, patientName = "Patient") => {
  try {
    if (Object.keys(labData).length === 0) {
      console.log("❌ No lab data to visualize");
      return null;
    }
    
    console.log("🔍 Lab data structure:", JSON.stringify(labData, null, 2));
    
    // Convert to the format expected by our visualization
    const formattedData = {};
    for (const [testName, data] of Object.entries(labData)) {
      console.log(`📊 Processing: ${testName} ->`, data);
      formattedData[testName] = [data.value, data.referenceRange];
    }
    
    console.log("📤 Sending to Flask:", JSON.stringify(formattedData, null, 2));
    
    const response = await axios.post(
      `${LAB_VISUALIZATION_SERVICE_URL}/create-from-data`,
      {
        lab_data: formattedData,
        patient_name: patientName
      },
      {
        headers: { 'Content-Type': 'application/json' },
        timeout: 30000
      }
    );

    console.log("📥 Flask response:", response.status, response.data);
    
    if (response.data && response.data.success) {
      console.log("✅ Visualization successful!");
      console.log(`📊 Chart: ${response.data.chart_filename}`);
      console.log(`⚠️ Abnormal: ${response.data.abnormal_count}`);
      return response.data;
    } else {
      console.log("❌ Flask returned success=false");
      return null;
    }

  } catch (error) {
    console.error("💥 Lab visualization error:", error.message);
    console.error("Stack:", error.stack);
    return null;
  }
};

// Function to call lab visualization service
const generateLabVisualization = async (filePath, patientName = "Patient") => {
  try {
    const formData = new FormData();
    formData.append('file', fs.createReadStream(filePath));
    formData.append('patient_name', patientName);

    const response = await axios.post(
      `${LAB_VISUALIZATION_SERVICE_URL}/analyze-lab-report`,
      formData,
      {
        headers: {
          ...formData.getHeaders(),
        },
        timeout: 30000 // 30 second timeout
      }
    );

    return response.data;
  } catch (error) {
    console.error("Lab visualization service error:", error.message);
    return null;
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

        // Check if this appears to be a lab report
        const hasLabData = /hemoglobin|hb|wbc|platelet|glucose|neutrophil|lymphocyte|eosinophil|lab|test result/i.test(resultText + fileText);
        
        if (hasLabData) {
          console.log("Detected lab report, attempting visualization...");
          
          // Try to extract lab data from the Gemini analysis
          const labData = extractLabDataFromGeminiText(resultText);
          console.log("Extracted lab data:", Object.keys(labData));
          
          if (Object.keys(labData).length > 0) {
            // Try to create visualization from extracted data
            const labVisualization = await createVisualizationFromLabData(labData, "Patient");
            
            if (labVisualization && labVisualization.success) {
              console.log("Lab visualization successful from Gemini data");
              
              resultText += `\n\n<div class="lab-visualization-section">
                <h3><strong>📊 Lab Results Visualization</strong></h3>
                <p>✅ Successfully extracted <strong>${Object.keys(labData).length}</strong> test results</p>
                ${labVisualization.abnormal_count > 0 ? 
                  `<p>⚠️ <strong>${labVisualization.abnormal_count}</strong> test(s) outside normal range</p>` : 
                  `<p>✅ All tests within normal range</p>`
                }
                <div class="chart-container" data-chart="${labVisualization.chart_filename}">
                  <img src="/api/analyze/lab-chart/${labVisualization.chart_filename}" alt="Lab Results Chart" style="max-width: 100%; height: auto; border: 1px solid #ddd; border-radius: 8px; margin-top: 10px;" />
                </div>
              </div>`;

              // Add abnormal results details if any
              if (labVisualization.abnormal_results && labVisualization.abnormal_results.length > 0) {
                resultText += `\n\n<div class="abnormal-results">
                  <h4><strong>🔍 Abnormal Test Results:</strong></h4>
                  <ul>`;
                
                labVisualization.abnormal_results.forEach(result => {
                  resultText += `<li><strong>${result.test}:</strong> ${result.value} (Normal: ${result.reference_range[0]}-${result.reference_range[1]}) - <em>${result.status}</em></li>`;
                });
                
                resultText += `</ul></div>`;
              }
            } else {
              console.log("Lab visualization failed, trying direct PDF analysis...");
              
              // Fallback to original PDF method
              const directVisualization = await generateLabVisualization(filePath, "Patient");
              if (directVisualization && directVisualization.success) {
                // Same visualization display code as above
                resultText += `\n\n<div class="lab-visualization-section">
                  <h3><strong>📊 Lab Results Visualization</strong></h3>
                  <p>✅ Successfully extracted <strong>${directVisualization.extracted_tests}</strong> test results</p>
                  ${directVisualization.abnormal_tests > 0 ? 
                    `<p>⚠️ <strong>${directVisualization.abnormal_tests}</strong> test(s) outside normal range</p>` : 
                    `<p>✅ All tests within normal range</p>`
                  }
                  <div class="chart-container" data-chart="${directVisualization.chart_filename}">
                    <img src="/api/analyze/lab-chart/${directVisualization.chart_filename}" alt="Lab Results Chart" style="max-width: 100%; height: auto; border: 1px solid #ddd; border-radius: 8px; margin-top: 10px;" />
                  </div>
                </div>`;
              } else {
                resultText += `\n\n<div class="lab-note">
                  <p>📊 <em>Note: This appears to be a lab report, but visualization could not be generated. The text analysis above contains the lab results.</em></p>
                </div>`;
              }
            }
          } else {
            resultText += `\n\n<div class="lab-note">
              <p>📊 <em>Note: This appears to be a lab report, but no numerical lab values could be extracted for visualization.</em></p>
            </div>`;
          }
        }
      }

      // 🧹 Clean up uploaded file
      await fs.promises.unlink(filePath);
    }

    //  Text-only Query
    else {
      // Check if this might be a lab query before choosing prompt
      const mightBeLabQuery = /hemoglobin|hb|wbc|platelet|glucose|neutrophil|lymphocyte|eosinophil|lab|test result|blood count|cbc|rbc|mcv|mch|mchc|rdw|tlc|basophil|monocyte/i.test(query);
      
      const systemPrompt = mightBeLabQuery ? getPromptForFile("pdf") : getPromptForFile("text");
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
      
      // Check if this appears to be a lab report query
      const hasLabData = /hemoglobin|hb|wbc|platelet|glucose|neutrophil|lymphocyte|eosinophil|lab|test result|blood count|cbc/i.test(query + resultText);
      
      if (hasLabData) {
        console.log("Detected lab data in text query, attempting visualization...");
        
        // Try to extract lab data from both the query and the Gemini response
        const labDataFromQuery = extractLabDataFromGeminiText(query);
        const labDataFromResponse = extractLabDataFromGeminiText(resultText);
        
        // Combine both extractions
        const labData = {...labDataFromQuery, ...labDataFromResponse};
        console.log("Extracted lab data from text:", Object.keys(labData));
        
        if (Object.keys(labData).length > 0) {
          // Try to create visualization from extracted data
          const labVisualization = await createVisualizationFromLabData(labData, "Patient");
          
          if (labVisualization && labVisualization.success) {
            console.log("Lab visualization successful from text query");
            
            resultText += `\n\n<div class="lab-visualization-section">
              <h3><strong>📊 Lab Results Visualization</strong></h3>
              <p>✅ Successfully extracted <strong>${Object.keys(labData).length}</strong> test results</p>
              ${labVisualization.abnormal_count > 0 ? 
                `<p>⚠️ <strong>${labVisualization.abnormal_count}</strong> test(s) outside normal range</p>` : 
                `<p>✅ All tests within normal range</p>`
              }
              <div class="chart-container" data-chart="${labVisualization.chart_filename}">
                <img src="/api/analyze/lab-chart/${labVisualization.chart_filename}" alt="Lab Results Chart" style="max-width: 100%; height: auto; border: 1px solid #ddd; border-radius: 8px; margin-top: 10px;" />
              </div>
            </div>`;

            // Add abnormal results details if any
            if (labVisualization.abnormal_results && labVisualization.abnormal_results.length > 0) {
              resultText += `\n\n<div class="abnormal-results">
                <h4><strong>🔍 Abnormal Test Results:</strong></h4>
                <ul>`;
              
              labVisualization.abnormal_results.forEach(result => {
                resultText += `<li><strong>${result.test}:</strong> ${result.value} (Normal: ${result.reference_range[0]}-${result.reference_range[1]}) - <em>${result.status}</em></li>`;
              });
              
              resultText += `</ul></div>`;
            }
          } else {
            console.log("Lab visualization failed for text query");
            resultText += `\n\n<div class="lab-note">
              <p>📊 <em>Note: Lab data detected but visualization could not be generated.</em></p>
            </div>`;
          }
        } else {
          resultText += `\n\n<div class="lab-note">
            <p>📊 <em>Note: This appears to contain lab-related content, but no numerical lab values could be extracted for visualization.</em></p>
          </div>`;
        }
      }
    }

    //  Clean and convert markdown to safe HTML
    const formattedResponse = resultText
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      .replace(/\n\n/g, "<br><br>")
      .replace(/\n/g, "<br>");

    const safeHtml = sanitizeHtml(formattedResponse, {
      allowedTags: sanitizeHtml.defaults.allowedTags.concat(["img", "br"]),
      allowedAttributes: {
        "*": ["style", "class", "data-chart"],
        "img": ["src", "alt", "style", "class"],
        "div": ["class", "data-chart", "style"]
      },
    });

    res.json({ response: safeHtml });
  } catch (err) {
    console.error("Gemini error:", err);
    res.status(500).json({ error: "Failed to analyze using Gemini." });
  }
});

// Route to serve lab chart images
router.get("/lab-chart/:filename", async (req, res) => {
  try {
    const { filename } = req.params;
    
    // Proxy request to lab visualization service
    const chartResponse = await axios.get(
      `${LAB_VISUALIZATION_SERVICE_URL}/get-chart/${filename}`,
      { responseType: 'stream' }
    );
    
    res.setHeader('Content-Type', 'image/png');
    chartResponse.data.pipe(res);
    
  } catch (error) {
    console.error("Error serving lab chart:", error.message);
    res.status(404).json({ error: "Chart not found" });
  }
});

export default router;
