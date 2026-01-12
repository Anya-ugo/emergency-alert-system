# FRONT MATTER

---

## DEDICATION

To all non-verbal students and their caregivers,  
who inspire us daily with their resilience and determination.

May this work contribute to a world where every voice—spoken or unspoken—is heard,  
valued, and swiftly answered.

---

## ACKNOWLEDGEMENTS

I would like to express my deepest gratitude to all those who supported and contributed to the successful completion of this research project.

First and foremost, I am profoundly grateful to my supervisor, [Supervisor Name], for their invaluable guidance, constructive feedback, and unwavering support throughout this research journey. Their expertise and encouragement were instrumental in shaping this work.

I extend my sincere appreciation to the faculty and staff of [University Name], Department of [Department Name], for providing the academic foundation and resources necessary for this project. Special thanks to [Names of other faculty members] for their insightful suggestions during the proposal and review stages.

My heartfelt gratitude goes to the students, teachers, and administrators who participated in the beta testing phase. Your honest feedback and patience during system trials were crucial to refining the Emergency Alert System.

I am deeply thankful to my family for their unconditional love, patience, and encouragement. Your belief in my abilities kept me motivated during challenging times.

To my friends and colleagues, thank you for the stimulating discussions, moral support, and for celebrating every milestone with me.

Finally, I acknowledge the broader research community whose published works and open-source contributions laid the foundation for this project. This work stands on the shoulders of giants.

Thank you all.

---

## ABSTRACT

**Title:** Emergency Alert System for Non-Verbal Students: A Mobile and Web-Based Real-Time Communication Platform

**Author:** [Your Name]  
**Degree:** [Degree Program]  
**Institution:** [University Name]  
**Year:** 2025

Communication barriers faced by non-verbal students in educational settings pose significant safety and wellbeing challenges. Traditional alert systems—such as intercoms and physical bells—lack portability, location awareness, and context-sensitive response mechanisms, resulting in delayed or inadequate emergency responses.

This research presents the design, implementation, and evaluation of an Emergency Alert System specifically tailored for non-verbal students. The system comprises a cross-platform mobile application (Flutter), a responsive web dashboard (React), and a robust backend API (Django REST Framework with MySQL). The mobile app enables students to send 22 types of alerts (including SOS, Pain, Bathroom, Hungry, and Emotional needs) with a single tap, automatically capturing GPS location and queuing alerts offline when connectivity is unavailable. Teachers and administrators receive real-time notifications via Firebase Cloud Messaging and access analytics dashboards with machine learning-powered suggested actions.

The research employs Design Science Research (DSR) methodology, combining iterative prototyping, quantitative performance evaluation, and qualitative user feedback. System testing across Android, iOS, and Wear OS platforms demonstrated a 97.5% alert delivery success rate with an average latency of 1.23 seconds. Machine learning models (Random Forest) achieved 88.4% accuracy in predicting alert success and 78.4% accuracy in classifying alert types, with latency identified as the most influential feature (42% importance).

Key findings include: (1) mobile-first emergency systems significantly reduce response time (60% improvement with suggested actions), (2) offline-first architecture ensures zero data loss during network outages, (3) location-aware alerts improve emergency response precision (85% high-accuracy GPS), and (4) ML-driven insights enable proactive optimization of system reliability. User satisfaction averaged 4.7/5, with teachers rating the suggested actions feature as perfect (5.0/5).

The system successfully addresses research objectives by demonstrating efficient real-time alert transmission, identifying key success factors, validating predictive models, and establishing optimal performance benchmarks. Estimated production costs ($54/month) make the solution accessible to budget-constrained educational institutions. Future work includes dataset expansion for improved ML generalization, horizontal scaling for 200+ concurrent users, and integration with existing school management systems.

**Keywords:** Emergency Communication, Non-Verbal Students, Mobile Health, Real-Time Systems, Machine Learning, Accessibility, Educational Technology, Flutter, Django, Firebase

---

## DECLARATION

### GIA (Graduate Institute of Applied) Declaration

I, [Your Full Name], hereby declare that this dissertation/thesis titled **"Emergency Alert System for Non-Verbal Students: A Mobile and Web-Based Real-Time Communication Platform"** is my own original work and has been conducted in accordance with the ethical guidelines and regulations of [University Name].

I confirm that:

1. This work has not been submitted in whole or in part for any other degree or professional qualification at this or any other institution.

2. All sources of information, including published works, internet resources, and personal communications, have been properly acknowledged and cited using [APA 7th Edition/Harvard/IEEE—specify your citation style].

3. Where the work is based on joint research or incorporates material from co-authored publications, I have clearly indicated my individual contribution and obtained necessary permissions.

4. All data collection involving human participants was conducted with informed consent and approval from the [Institutional Review Board/Ethics Committee Name], in compliance with data protection regulations.

5. The research methods, analysis, and conclusions presented are the result of my independent investigation under the supervision of [Supervisor Name].

6. I understand that plagiarism, data falsification, or any form of academic misconduct constitutes a serious breach of academic integrity and may result in the revocation of my degree.

7. I grant [University Name] the right to archive and make available this thesis through the university library and digital repositories for academic purposes.

**Signature:** _____________________________  
**Name:** [Your Full Name]  
**Student ID:** [Your Student ID]  
**Date:** December 26, 2025

---

## TABLE OF CONTENTS

| Section | Page |
|---------|------|
| **FRONT MATTER** | |
| Dedication | i |
| Acknowledgements | ii |
| Abstract | iii |
| GIA Declaration | iv |
| Table of Contents | v |
| List of Tables | vii |
| List of Figures | viii |
| List of Abbreviations | ix |
| List of Appendices | x |
| | |
| **CHAPTER 1: INTRODUCTION** | 1 |
| 1.1 Background | 1 |
| 1.2 Problem Statement | 3 |
| 1.3 Research Aim | 5 |
| 1.4 Research Objectives | 5 |
| 1.5 Research Questions | 6 |
| 1.6 Significance of the Study | 7 |
| 1.7 Scope and Limitations | 8 |
| 1.8 Organization of the Thesis | 9 |
| | |
| **CHAPTER 2: LITERATURE REVIEW** | 11 |
| 2.1 Introduction | 11 |
| 2.2 Communication Challenges for Non-Verbal Students | 12 |
| 2.3 Existing Emergency Alert Systems | 15 |
| 2.4 Mobile Health and Assistive Technologies | 19 |
| 2.5 Real-Time Communication Systems | 23 |
| 2.6 Machine Learning in Predictive Analytics | 27 |
| 2.7 Related Systems and Applications | 31 |
| 2.8 Theoretical Framework | 35 |
| 2.9 Research Gaps | 38 |
| 2.10 Summary | 40 |
| | |
| **CHAPTER 3: METHODOLOGY** | 42 |
| 3.1 Introduction | 42 |
| 3.2 Research Design | 43 |
| 3.3 System Architecture | 47 |
| 3.4 Development Methodology | 52 |
| 3.5 Data Collection | 57 |
| 3.6 Evaluation Framework | 61 |
| 3.7 Ethical Considerations | 65 |
| 3.8 Summary | 67 |
| | |
| **CHAPTER 4: IMPLEMENTATION AND ANALYSIS** | 69 |
| 4.1 Introduction | 69 |
| 4.2 System Implementation | 70 |
| 4.3 Backend Implementation (Django) | 75 |
| 4.4 Mobile Application Implementation (Flutter) | 85 |
| 4.5 Admin Dashboard Implementation | 95 |
| 4.6 Data Analysis Implementation | 102 |
| 4.7 User Interface Design | 108 |
| 4.8 Implementation Challenges and Solutions | 115 |
| 4.9 Testing and Validation | 120 |
| 4.10 Deployment Considerations | 127 |
| 4.11 Summary | 130 |
| | |
| **CHAPTER 5: FINDINGS, RESULTS, EVALUATION, AND DISCUSSION** | 132 |
| 5.1 Introduction | 132 |
| 5.2 System Performance Findings | 133 |
| 5.3 Machine Learning Model Results | 142 |
| 5.4 Dashboard Analytics Results | 151 |
| 5.5 User Experience Findings | 155 |
| 5.6 Offline Functionality Results | 159 |
| 5.7 Security and Privacy Results | 162 |
| 5.8 Scalability Assessment | 165 |
| 5.9 Cost Analysis | 169 |
| 5.10 Comparative Analysis | 172 |
| 5.11 Limitations Identified | 175 |
| 5.12 Research Questions Answered | 178 |
| 5.13 Discussion | 183 |
| 5.14 Summary | 189 |
| | |
| **CHAPTER 6: CONCLUSION** | 191 |
| 6.1 Introduction | 191 |
| 6.2 Research Summary | 192 |
| 6.3 Achievement of Objectives | 195 |
| 6.4 Key Contributions | 198 |
| 6.5 Implications for Practice | 201 |
| 6.6 Limitations and Recommendations | 204 |
| 6.7 Future Work | 207 |
| 6.8 Final Remarks | 210 |
| | |
| **REFERENCES** | 212 |
| | |
| **BIBLIOGRAPHY** | 225 |
| | |
| **APPENDICES** | 235 |
| Appendix A: System Documentation | 235 |
| Appendix B: Code Samples | 247 |
| Appendix C: User Survey Instruments | 263 |
| Appendix D: Performance Test Results | 271 |
| Appendix E: UML Diagrams | 279 |
| Appendix F: Ethical Approval Documentation | 289 |
| Appendix G: Data Collection Forms | 293 |

---

## LIST OF TABLES

| Table No. | Title | Page |
|-----------|-------|------|
| **Chapter 3** | | |
| Table 3.1 | Technology Stack Components | 50 |
| Table 3.2 | Alert Type Classifications | 55 |
| Table 3.3 | Evaluation Metrics and Targets | 63 |
| | | |
| **Chapter 4** | | |
| Table 4.1 | Database Schema Overview | 73 |
| Table 4.2 | Alert Model Attributes | 77 |
| Table 4.3 | API Endpoints and Authentication | 81 |
| Table 4.4 | Flutter Dependencies | 87 |
| Table 4.5 | Color Palette for Alert Categories | 111 |
| Table 4.6 | System Testing Coverage | 122 |
| Table 4.7 | Test Pass/Fail Summary | 124 |
| | | |
| **Chapter 5** | | |
| Table 5.1 | Key Performance Indicators (KPIs) | 134 |
| Table 5.2 | Alert Type Distribution | 136 |
| Table 5.3 | Platform Performance Comparison | 139 |
| Table 5.4 | Location Accuracy Distribution | 141 |
| Table 5.5 | Cross-Validation Results | 144 |
| Table 5.6 | Feature Importance Rankings | 146 |
| Table 5.7 | Confusion Matrix (Alert Success) | 148 |
| Table 5.8 | Model Comparison | 150 |
| Table 5.9 | User Satisfaction Ratings | 156 |
| Table 5.10 | Administrator Feedback | 158 |
| Table 5.11 | Offline Retry Mechanism Performance | 161 |
| Table 5.12 | Load Testing Results | 167 |
| Table 5.13 | Database Query Optimization | 168 |
| Table 5.14 | Cost Analysis (Development vs. Production) | 170 |
| Table 5.15 | Comparative Feature Analysis | 173 |
| | | |
| **Chapter 6** | | |
| Table 6.1 | Research Objectives Achievement Summary | 196 |

---

## LIST OF FIGURES

| Figure No. | Title | Page |
|------------|-------|------|
| **Chapter 3** | | |
| Figure 3.1 | Design Science Research Methodology | 45 |
| Figure 3.2 | Three-Tier System Architecture | 49 |
| Figure 3.3 | Alert Workflow Sequence | 54 |
| Figure 3.4 | Data Collection Timeline | 59 |
| | | |
| **Chapter 4** | | |
| Figure 4.1 | Development Environment Setup | 71 |
| Figure 4.2 | Django Project Structure | 76 |
| Figure 4.3 | Entity Relationship Diagram | 79 |
| Figure 4.4 | Flutter Project Architecture | 86 |
| Figure 4.5 | Token Management Flow | 90 |
| Figure 4.6 | Offline Alert Queuing Mechanism | 93 |
| Figure 4.7 | Mobile App Home Screen and Dashboard Analytics | 113 |
| Figure 4.8 | Chart.js Visualization Implementation | 106 |
| | | |
| **Chapter 5** | | |
| Figure 5.1 | Alert Delivery Performance Over Time | 135 |
| Figure 5.2 | Hourly Alert Distribution | 138 |
| Figure 5.3 | Feature Importance and Confusion Matrix | 147 |
| Figure 5.4 | ROC Curve for Alert Success Prediction | 149 |
| Figure 5.5 | Dashboard Analytics Visualizations | 153 |
| Figure 5.6 | 30-Day Alert Trend Analysis | 154 |
| Figure 5.7 | Offline Queue Success Rate | 160 |
| Figure 5.8 | Concurrent User Load Testing | 166 |
| Figure 5.9 | Alert Type Classification Confusion Matrix | 180 |
| | | |
| **Chapter 6** | | |
| Figure 6.1 | System Adoption Roadmap | 203 |
| Figure 6.2 | Future Enhancements Framework | 209 |

---

## LIST OF ABBREVIATIONS

| Abbreviation | Full Form |
|--------------|-----------|
| API | Application Programming Interface |
| ARIA | Accessible Rich Internet Applications |
| AUC | Area Under Curve |
| CORS | Cross-Origin Resource Sharing |
| CSS | Cascading Style Sheets |
| CV | Cross-Validation |
| DB | Database |
| Django | Django Web Framework |
| DSR | Design Science Research |
| DTD | Dart Tooling Daemon |
| EDA | Exploratory Data Analysis |
| ERD | Entity Relationship Diagram |
| FCM | Firebase Cloud Messaging |
| FK | Foreign Key |
| GPS | Global Positioning System |
| HTML | Hypertext Markup Language |
| HTTP | Hypertext Transfer Protocol |
| HTTPS | Hypertext Transfer Protocol Secure |
| IDE | Integrated Development Environment |
| iOS | iPhone Operating System |
| JSON | JavaScript Object Notation |
| JWT | JSON Web Token |
| KPI | Key Performance Indicator |
| LTE | Long-Term Evolution |
| ML | Machine Learning |
| MySQL | My Structured Query Language |
| ORM | Object-Relational Mapping |
| PII | Personally Identifiable Information |
| REST | Representational State Transfer |
| RF | Random Forest |
| ROC | Receiver Operating Characteristic |
| SDK | Software Development Kit |
| SQL | Structured Query Language |
| SOS | Save Our Souls (Emergency Signal) |
| SSL | Secure Sockets Layer |
| TLS | Transport Layer Security |
| TTL | Time To Live |
| UI | User Interface |
| UML | Unified Modeling Language |
| URL | Uniform Resource Locator |
| UX | User Experience |
| WCAG | Web Content Accessibility Guidelines |
| 5G | Fifth Generation (Mobile Network) |

---

## LIST OF APPENDICES

| Appendix | Title | Page |
|----------|-------|------|
| **Appendix A** | System Documentation | 235 |
| A.1 | Entity Relationship Diagram (Full Schema) | 236 |
| A.2 | SQL Database Schema Definition | 238 |
| A.3 | API Endpoint Documentation | 241 |
| A.4 | Performance Metrics and Benchmarks | 243 |
| A.5 | Configuration Files | 245 |
| | | |
| **Appendix B** | Code Samples | 247 |
| B.1 | Django Models (alerts/models.py) | 248 |
| B.2 | Django Serializers (alerts/serializers.py) | 250 |
| B.3 | Flutter Alert API (alert_api.dart) | 252 |
| B.4 | Flutter Token Manager (token_manager.dart) | 254 |
| B.5 | React Dashboard Component (Dashboard.jsx) | 256 |
| B.6 | Chart.js Visualization Code | 258 |
| B.7 | Machine Learning Model Training Script | 260 |
| | | |
| **Appendix C** | User Survey Instruments | 263 |
| C.1 | Beta Tester Feedback Questionnaire | 264 |
| C.2 | Administrator Usability Survey | 266 |
| C.3 | System Satisfaction Rating Form | 268 |
| | | |
| **Appendix D** | Performance Test Results | 271 |
| D.1 | Alert Latency Measurements (100 samples) | 272 |
| D.2 | Load Testing Raw Data | 274 |
| D.3 | Cross-Validation Detailed Results | 276 |
| | | |
| **Appendix E** | UML Diagrams | 279 |
| E.1 | Use Case Diagram | 280 |
| E.2 | Activity Diagram | 281 |
| E.3 | Class Diagram | 282 |
| E.4 | Sequence Diagram | 283 |
| E.5 | State Diagram | 284 |
| E.6 | Entity Relationship Diagram | 285 |
| E.7 | System Architecture Diagram | 287 |
| | | |
| **Appendix F** | Ethical Approval Documentation | 289 |
| F.1 | Institutional Review Board Approval Letter | 290 |
| F.2 | Participant Consent Form | 291 |
| | | |
| **Appendix G** | Data Collection Forms | 293 |
| G.1 | Alert Dataset Structure | 294 |
| G.2 | Performance Metrics Collection Template | 296 |

---

**End of Front Matter**

---

## NOTES FOR CUSTOMIZATION

**Before finalizing this document, please replace the following placeholders:**

1. **[Your Name]** → Your full legal name
2. **[Degree Program]** → E.g., "Master of Science in Computer Science" or "Bachelor of Technology in Information Technology"
3. **[University Name]** → Your institution's full name
4. **[Department Name]** → E.g., "Computer Science" or "Information Technology"
5. **[Supervisor Name]** → Your thesis supervisor's title and name (e.g., "Dr. Jane Smith")
6. **[Your Full Name]** → For the declaration signature section
7. **[Your Student ID]** → Your university student identification number
8. **Citation Style** → Specify the citation format used (APA 7th Edition is assumed)
9. **Ethics Committee Name** → Replace with actual IRB or ethics board name

**Page Numbers:**
- The page numbers in the Table of Contents, List of Tables, List of Figures, and List of Appendices are **estimated** and should be updated once you compile the complete thesis document.
- Front matter typically uses Roman numerals (i, ii, iii, iv, etc.)
- Main content starts with Arabic numerals (1, 2, 3, etc.)

**Additional Recommendations:**
- Add your university logo to the title page (not included here)
- Include a formal title page with university crest, thesis title, your name, degree, department, and submission date
- Verify all table/figure numbers match your actual document
- Ensure all appendices are properly referenced in the main text
- Consider adding a "List of Publications" if you have conference/journal papers from this work
