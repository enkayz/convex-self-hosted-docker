#!/usr/bin/env node

/**
 * Authentication Test Suite for Self-Hosted Convex
 * Tests various auth scenarios including JWT, password, and anonymous auth
 */

import { config } from 'dotenv';
import { SignJWT, importPKCS8 } from 'jose';
import { ConvexHttpClient } from 'convex/browser';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// Load environment variables from parent .env
config({ path: path.join(__dirname, '../.env') });

const BACKEND_URL = process.env.CONVEX_SELF_HOSTED_URL || 'http://127.0.0.1:3210';
const ADMIN_KEY = process.env.CONVEX_SELF_HOSTED_ADMIN_KEY;
const JWT_PRIVATE_KEY = process.env.JWT_PRIVATE_KEY;

// Test configuration
const TEST_CONFIG = {
  verbose: true,
  testUser: {
    email: 'test@example.com',
    password: 'TestPassword123!',
    name: 'Test User'
  }
};

// Color codes for output
const colors = {
  reset: '\x1b[0m',
  green: '\x1b[32m',
  red: '\x1b[31m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m'
};

// Test result tracking
let testResults = {
  passed: 0,
  failed: 0,
  tests: []
};

/**
 * Log test result
 */
function logTest(name, success, details = '') {
  const status = success ? 
    `${colors.green}✅ PASS${colors.reset}` : 
    `${colors.red}❌ FAIL${colors.reset}`;
  
  console.log(`  ${status} ${name}`);
  if (details && (TEST_CONFIG.verbose || !success)) {
    console.log(`      ${colors.yellow}→${colors.reset} ${details}`);
  }
  
  testResults.tests.push({ name, success, details });
  if (success) {
    testResults.passed++;
  } else {
    testResults.failed++;
  }
}

/**
 * Test backend connectivity
 */
async function testBackendConnection() {
  console.log(`\n${colors.blue}Testing Backend Connection${colors.reset}`);
  
  try {
    // Test admin key
    const response = await fetch(`${BACKEND_URL}/api/check_admin_key?adminKey=${ADMIN_KEY}`);
    const data = await response.json();
    logTest('Admin key validation', data.success === true, `Response: ${JSON.stringify(data)}`);
    
    // Test health endpoint
    const healthResponse = await fetch(`${BACKEND_URL}/version`);
    logTest('Backend health check', healthResponse.ok, `Status: ${healthResponse.status}`);
    
  } catch (error) {
    logTest('Backend connection', false, error.message);
  }
}

/**
 * Test JWT generation and validation
 */
async function testJWTAuth() {
  console.log(`\n${colors.blue}Testing JWT Authentication${colors.reset}`);
  
  try {
    if (!JWT_PRIVATE_KEY) {
      logTest('JWT configuration', false, 'JWT_PRIVATE_KEY not found in environment');
      return;
    }
    
    // Parse and import the private key
    const privateKeyPEM = JWT_PRIVATE_KEY.replace(/ /g, '\n')
      .replace('-----BEGIN\nPRIVATE\nKEY-----', '-----BEGIN PRIVATE KEY-----')
      .replace('-----END\nPRIVATE\nKEY-----', '-----END PRIVATE KEY-----');
    
    const privateKey = await importPKCS8(privateKeyPEM, 'RS256');
    logTest('JWT private key parsing', true, 'Successfully imported PKCS8 key');
    
    // Generate a test JWT
    const jwt = await new SignJWT({
      sub: 'test_user_123',
      email: 'jwt@example.com',
      name: 'JWT Test User'
    })
      .setProtectedHeader({ alg: 'RS256' })
      .setIssuedAt()
      .setExpirationTime('2h')
      .setIssuer('convex-self-hosted')
      .sign(privateKey);
    
    logTest('JWT generation', true, `Token length: ${jwt.length}`);
    
    // Test JWT with backend
    const authResponse = await fetch(`${BACKEND_URL}/api/auth`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${jwt}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ action: 'validate' })
    });
    
    logTest('JWT validation endpoint', authResponse.ok, `Status: ${authResponse.status}`);
    
  } catch (error) {
    logTest('JWT authentication', false, error.message);
  }
}

/**
 * Test Convex client connection
 */
async function testConvexClient() {
  console.log(`\n${colors.blue}Testing Convex Client${colors.reset}`);
  
  try {
    const client = new ConvexHttpClient(BACKEND_URL);
    logTest('Convex client initialization', true, 'Client created successfully');
    
    // Try to query without auth (should work for public queries)
    try {
      const messages = await client.query('messages:list', { limit: 5 });
      logTest('Public query execution', true, `Retrieved ${messages?.length || 0} messages`);
    } catch (error) {
      logTest('Public query execution', false, error.message);
    }
    
  } catch (error) {
    logTest('Convex client', false, error.message);
  }
}

/**
 * Test auth endpoints
 */
async function testAuthEndpoints() {
  console.log(`\n${colors.blue}Testing Auth Endpoints${colors.reset}`);
  
  const endpoints = [
    '/.well-known/openid-configuration',
    '/.well-known/jwks.json',
    '/api/auth'
  ];
  
  for (const endpoint of endpoints) {
    try {
      const response = await fetch(`${BACKEND_URL}${endpoint}`);
      logTest(`Endpoint ${endpoint}`, response.ok, `Status: ${response.status}`);
      
      if (response.ok && TEST_CONFIG.verbose) {
        const contentType = response.headers.get('content-type');
        if (contentType?.includes('json')) {
          const data = await response.json();
          console.log(`      Response: ${JSON.stringify(data).substring(0, 100)}...`);
        }
      }
    } catch (error) {
      logTest(`Endpoint ${endpoint}`, false, error.message);
    }
  }
}

/**
 * Test password authentication flow
 */
async function testPasswordAuth() {
  console.log(`\n${colors.blue}Testing Password Authentication${colors.reset}`);
  
  try {
    const client = new ConvexHttpClient(BACKEND_URL);
    
    // Test sign up
    const signUpResponse = await fetch(`${BACKEND_URL}/auth/signUp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        provider: 'password',
        params: {
          email: TEST_CONFIG.testUser.email,
          password: TEST_CONFIG.testUser.password,
          name: TEST_CONFIG.testUser.name
        }
      })
    });
    
    logTest('Password sign up', signUpResponse.ok || signUpResponse.status === 409, 
      `Status: ${signUpResponse.status}`);
    
    // Test sign in
    const signInResponse = await fetch(`${BACKEND_URL}/auth/signIn`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        provider: 'password',
        params: {
          email: TEST_CONFIG.testUser.email,
          password: TEST_CONFIG.testUser.password
        }
      })
    });
    
    logTest('Password sign in', signInResponse.ok, `Status: ${signInResponse.status}`);
    
    if (signInResponse.ok) {
      const authData = await signInResponse.json();
      logTest('Auth token received', !!authData.token, 
        authData.token ? 'Token present' : 'No token in response');
    }
    
  } catch (error) {
    logTest('Password authentication', false, error.message);
  }
}

/**
 * Test anonymous authentication
 */
async function testAnonymousAuth() {
  console.log(`\n${colors.blue}Testing Anonymous Authentication${colors.reset}`);
  
  try {
    const response = await fetch(`${BACKEND_URL}/auth/signIn`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        provider: 'anonymous',
        params: {}
      })
    });
    
    logTest('Anonymous sign in', response.ok, `Status: ${response.status}`);
    
    if (response.ok) {
      const authData = await response.json();
      logTest('Anonymous session created', !!authData.sessionId, 
        authData.sessionId ? 'Session ID present' : 'No session ID');
    }
    
  } catch (error) {
    logTest('Anonymous authentication', false, error.message);
  }
}

/**
 * Test authenticated operations
 */
async function testAuthenticatedOperations() {
  console.log(`\n${colors.blue}Testing Authenticated Operations${colors.reset}`);
  
  try {
    // This would require a valid auth token from previous tests
    // For now, we'll test the structure
    
    const client = new ConvexHttpClient(BACKEND_URL);
    
    // Test that protected endpoints require auth
    try {
      await client.mutation('messages:create', { text: 'Test message' });
      logTest('Protected mutation without auth', false, 'Should have failed but succeeded');
    } catch (error) {
      logTest('Protected mutation without auth', true, 'Correctly rejected: ' + error.message);
    }
    
    // Test public queries work
    try {
      const users = await client.query('users:listUsers', { limit: 5 });
      logTest('Public user list query', true, `Retrieved ${users?.length || 0} users`);
    } catch (error) {
      logTest('Public user list query', false, error.message);
    }
    
  } catch (error) {
    logTest('Authenticated operations', false, error.message);
  }
}

/**
 * Generate test report
 */
function generateReport() {
  console.log(`\n${colors.blue}═══════════════════════════════════════${colors.reset}`);
  console.log(`${colors.blue}         TEST RESULTS SUMMARY${colors.reset}`);
  console.log(`${colors.blue}═══════════════════════════════════════${colors.reset}\n`);
  
  const total = testResults.passed + testResults.failed;
  const passRate = total > 0 ? ((testResults.passed / total) * 100).toFixed(1) : 0;
  
  console.log(`  Total Tests: ${total}`);
  console.log(`  ${colors.green}Passed: ${testResults.passed}${colors.reset}`);
  console.log(`  ${colors.red}Failed: ${testResults.failed}${colors.reset}`);
  console.log(`  Pass Rate: ${passRate}%`);
  
  if (testResults.failed > 0) {
    console.log(`\n${colors.red}Failed Tests:${colors.reset}`);
    testResults.tests
      .filter(t => !t.success)
      .forEach(t => {
        console.log(`  • ${t.name}`);
        if (t.details) {
          console.log(`    ${colors.yellow}${t.details}${colors.reset}`);
        }
      });
  }
  
  console.log(`\n${colors.blue}═══════════════════════════════════════${colors.reset}`);
  
  // Exit with appropriate code
  process.exit(testResults.failed > 0 ? 1 : 0);
}

/**
 * Main test runner
 */
async function runTests() {
  console.log(`${colors.blue}═══════════════════════════════════════${colors.reset}`);
  console.log(`${colors.blue}   CONVEX AUTH TEST SUITE${colors.reset}`);
  console.log(`${colors.blue}   Self-Hosted Instance${colors.reset}`);
  console.log(`${colors.blue}═══════════════════════════════════════${colors.reset}`);
  console.log(`\n  Backend URL: ${BACKEND_URL}`);
  console.log(`  Admin Key: ${ADMIN_KEY ? '✓ Configured' : '✗ Missing'}`);
  console.log(`  JWT Key: ${JWT_PRIVATE_KEY ? '✓ Configured' : '✗ Missing'}`);
  
  // Run test suites
  await testBackendConnection();
  await testAuthEndpoints();
  await testJWTAuth();
  await testConvexClient();
  await testPasswordAuth();
  await testAnonymousAuth();
  await testAuthenticatedOperations();
  
  // Generate report
  generateReport();
}

// Run tests
runTests().catch(error => {
  console.error(`${colors.red}Test suite failed:${colors.reset}`, error);
  process.exit(1);
});