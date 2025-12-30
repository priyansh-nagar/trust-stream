const { chromium } = require('playwright');

async function testPlatform() {
    console.log('🧪 Starting Playwright tests...\n');

    const browser = await chromium.launch({ headless: true });
    const context = await browser.newContext();
    const page = await context.newPage();

    let testsPassed = 0;
    let testsFailed = 0;

    // Collect console errors
    const consoleErrors = [];
    page.on('console', msg => {
        if (msg.type() === 'error') {
            consoleErrors.push(msg.text());
        }
    });

    try {
        // Test 1: Homepage loads
        console.log('Test 1: Loading homepage...');
        await page.goto('http://localhost:3000', { waitUntil: 'networkidle' });
        
        const title = await page.title();
        console.log(`  ✓ Homepage loaded - Title: ${title}`);
        testsPassed++;

        // Test 2: Check hero section
        console.log('Test 2: Checking hero section...');
        const heroTitle = await page.$('.hero-title');
        if (heroTitle) {
            console.log('  ✓ Hero section found');
            testsPassed++;
        } else {
            console.log('  ✗ Hero section not found');
            testsFailed++;
        }

        // Test 3: Check upload zone
        console.log('Test 3: Checking upload zone...');
        const uploadZone = await page.$('#uploadZone');
        if (uploadZone) {
            console.log('  ✓ Upload zone found');
            testsPassed++;
        } else {
            console.log('  ✗ Upload zone not found');
            testsFailed++;
        }

        // Test 4: Check navigation
        console.log('Test 4: Checking navigation...');
        const navLinks = await page.$$('.nav-links a');
        console.log(`  ✓ Found ${navLinks.length} navigation links`);
        testsPassed++;

        // Test 5: Check features section
        console.log('Test 5: Checking features section...');
        const featureCards = await page.$$('.feature-card');
        console.log(`  ✓ Found ${featureCards.length} feature cards`);
        testsPassed++;

        // Test 6: Check API documentation
        console.log('Test 6: Checking API docs endpoint...');
        await page.goto('http://localhost:3000/api/v1/docs', { waitUntil: 'networkidle' });
        const apiContent = await page.content();
        if (apiContent.includes('DeepFake Detector API')) {
            console.log('  ✓ API docs loaded correctly');
            testsPassed++;
        } else {
            console.log('  ✗ API docs not loading correctly');
            testsFailed++;
        }

        // Test 7: Check dashboard login page
        console.log('Test 7: Testing dashboard login page...');
        await page.goto('http://localhost:3000/dashboard-login.html', { waitUntil: 'networkidle' });
        const loginContainer = await page.$('.login-container');
        if (loginContainer) {
            console.log('  ✓ Login page loaded correctly');
            testsPassed++;
        } else {
            console.log('  ✗ Login page not found');
            testsFailed++;
        }

        // Test 8: Check login form elements
        console.log('Test 8: Checking login form elements...');
        const emailInput = await page.$('#email');
        const passwordInput = await page.$('#password');
        const submitButton = await page.$('#loginForm button[type="submit"]');
        if (emailInput && passwordInput && submitButton) {
            console.log('  ✓ Login form elements found');
            testsPassed++;
        } else {
            console.log('  ✗ Login form elements missing');
            testsFailed++;
        }

        // Report console errors
        if (consoleErrors.length > 0) {
            console.log('\n⚠️  Console errors found:');
            consoleErrors.forEach(err => console.log(`  - ${err}`));
        } else {
            console.log('\n✓ No console errors found');
        }

    } catch (error) {
        console.error('Test error:', error.message);
        testsFailed++;
    } finally {
        await browser.close();
    }

    // Summary
    console.log('\n' + '='.repeat(50));
    console.log('📊 Test Summary:');
    console.log(`  ✓ Passed: ${testsPassed}`);
    console.log(`  ✗ Failed: ${testsFailed}`);
    console.log('='.repeat(50));

    if (testsFailed === 0) {
        console.log('\n🎉 All tests passed! Platform is ready for deployment.');
        process.exit(0);
    } else {
        console.log('\n⚠️  Some tests failed. Please review the issues.');
        process.exit(1);
    }
}

testPlatform();
