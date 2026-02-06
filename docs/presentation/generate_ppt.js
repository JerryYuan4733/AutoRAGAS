const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');

// Path to html2pptx utility in agent skills
const html2pptxPath = path.resolve(__dirname, '../../.agent/skills/pptx/scripts/html2pptx.js');
const html2pptx = require(html2pptxPath);

async function createPresentation() {
    console.log('Starting PPT generation...');
    
    const pptx = new pptxgen();
    pptx.layout = 'LAYOUT_16x9';
    pptx.author = 'RAGFlow Ops Team';
    pptx.title = 'RAGFlow 知识库运营培训';

    const slidesDir = path.join(__dirname, 'slides');
    // List of slides in order
    const slideFiles = [
        'slide1_title.html',
        'slide2_what_is_kb.html',
        'slide3_formats.html',
        'slide4_prep_qa.html',
        'slide5_modes.html',
        'slide6_testing.html',
        'slide7_maintenance.html',
        'slide8_end.html'
    ];

    for (const file of slideFiles) {
        const filePath = path.join(slidesDir, file);
        if (!fs.existsSync(filePath)) {
            console.error(`Slide file not found: ${filePath}`);
            continue;
        }
        
        console.log(`Processing ${file}...`);
        try {
            await html2pptx(filePath, pptx);
        } catch (err) {
            console.error(`Error processing ${file}:`, err);
        }
    }

    const outputPath = path.join(__dirname, 'RAGFlow_Training_Manual.pptx');
    await pptx.writeFile({ fileName: outputPath });
    console.log(`Presentation created successfully at: ${outputPath}`);
}

createPresentation().catch(err => {
    console.error('Fatal error:', err);
    process.exit(1);
});
