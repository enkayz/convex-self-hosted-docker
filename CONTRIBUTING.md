# 🤝 Contributing Guide

Thank you for your interest in contributing to the Convex Self-Hosted Docker solution! This guide will help you get started with contributing to the project.

## Table of Contents
- [Code of Conduct](#code-of-conduct)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Contribution Process](#contribution-process)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Community](#community)

## Code of Conduct

### Our Pledge

We are committed to providing a friendly, safe, and welcoming environment for all contributors, regardless of experience level, gender identity and expression, sexual orientation, disability, personal appearance, body size, race, ethnicity, age, religion, nationality, or other similar characteristics.

### Expected Behavior

- Be respectful and inclusive
- Welcome newcomers and help them get started
- Focus on constructive criticism
- Accept feedback gracefully
- Prioritize the community's best interests

### Unacceptable Behavior

- Harassment, discrimination, or offensive comments
- Personal attacks or trolling
- Publishing private information without consent
- Any conduct that could reasonably be considered inappropriate

## How to Contribute

### Types of Contributions

We welcome various types of contributions:

#### 🐛 Bug Reports
- Search existing issues before creating a new one
- Provide detailed reproduction steps
- Include system information and error messages
- Attach relevant logs and screenshots

#### ✨ Feature Requests
- Explain the use case and benefits
- Provide examples of how it would work
- Consider backward compatibility
- Be open to alternative solutions

#### 🔧 Code Contributions
- Bug fixes
- New features
- Performance improvements
- Security enhancements
- Test coverage improvements

#### 📚 Documentation
- Fix typos and grammar
- Improve clarity and examples
- Add missing documentation
- Translate documentation

#### 💡 Ideas and Discussions
- Architecture improvements
- Best practices suggestions
- Community building initiatives

## Development Setup

### Prerequisites

1. **Fork and Clone**
```bash
# Fork the repository on GitHub
git clone https://github.com/YOUR_USERNAME/convex-self-hosted-docker.git
cd convex-self-hosted-docker
git remote add upstream https://github.com/ORIGINAL_ORG/convex-self-hosted-docker.git
```

2. **Install Dependencies**
```bash
# Docker and Docker Compose
docker --version  # Should be 20.10+
docker-compose --version  # Should be 2.0+

# Node.js for NextJS development
node --version  # Should be 18+
npm install

# Python with UV for Python development
python --version  # Should be 3.11+
pip install uv
uv venv
source .venv/bin/activate
```

3. **Setup Environment**
```bash
cp .env.example .env
./generate_admin_key.sh
# Edit .env with your configuration
```

4. **Start Services**
```bash
./start.sh
docker-compose ps  # Verify all services are running
```

### Development Workflow

1. **Create a Branch**
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/issue-description
```

2. **Make Changes**
- Write clean, documented code
- Follow existing patterns and conventions
- Add tests for new functionality
- Update documentation as needed

3. **Test Your Changes**
```bash
# Run tests
npm test
uv run pytest

# Check linting
npm run lint
uv run black .
uv run flake8

# Test Docker build
docker-compose build
docker-compose up -d
```

4. **Commit Your Changes**
```bash
git add .
git commit -m "type(scope): description

- Detailed explanation of changes
- Reference issues: Fixes #123"
```

Commit message types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Test additions or changes
- `chore`: Maintenance tasks

## Contribution Process

### Pull Request Process

1. **Update Your Fork**
```bash
git fetch upstream
git checkout main
git merge upstream/main
```

2. **Push Your Branch**
```bash
git push origin feature/your-feature-name
```

3. **Create Pull Request**
- Go to GitHub and create a PR from your branch
- Fill out the PR template completely
- Link related issues
- Request reviews from maintainers

4. **PR Requirements**
- [ ] All tests pass
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] Commit messages are clear
- [ ] PR description explains changes
- [ ] No merge conflicts

### Review Process

1. **Automated Checks**
   - CI/CD pipeline runs tests
   - Code quality checks
   - Security scanning

2. **Code Review**
   - At least one maintainer approval required
   - Address feedback constructively
   - Make requested changes promptly

3. **Merge**
   - Maintainer merges after approval
   - Branch is deleted after merge
   - Issue is closed if applicable

## Coding Standards

### TypeScript/JavaScript

```typescript
// Use clear, descriptive names
export const getUserById = async (userId: string): Promise<User | null> => {
  // Add input validation
  if (!userId) {
    throw new Error("User ID is required");
  }
  
  // Use try-catch for error handling
  try {
    const user = await db.get(userId);
    return user;
  } catch (error) {
    console.error("Error fetching user:", error);
    throw error;
  }
};

// Document complex functions
/**
 * Processes batch user updates
 * @param updates - Array of user updates
 * @returns Array of results with success/failure status
 */
export const batchUpdateUsers = async (updates: UserUpdate[]): Promise<UpdateResult[]> => {
  // Implementation
};
```

### Python

```python
# Follow PEP 8 style guide
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)

class ConvexManager:
    """Manager class for Convex operations."""
    
    def __init__(self, url: str, admin_key: str):
        """
        Initialize Convex manager.
        
        Args:
            url: Backend URL
            admin_key: Admin authentication key
        """
        self.url = url
        self.admin_key = admin_key
    
    async def query(
        self, 
        function: str, 
        args: Optional[Dict] = None
    ) -> Any:
        """
        Execute a Convex query.
        
        Args:
            function: Function name
            args: Optional arguments
            
        Returns:
            Query result
            
        Raises:
            ConvexError: If query fails
        """
        # Implementation with proper error handling
        try:
            # Query logic
            pass
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise
```

### Docker

```dockerfile
# Use specific versions
FROM node:18-alpine

# Add labels
LABEL maintainer="walid@acceleate.com"
LABEL version="1.0.0"

# Use multi-stage builds for smaller images
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

FROM node:18-alpine
WORKDIR /app
COPY --from=builder /app/node_modules ./node_modules
COPY . .
CMD ["node", "index.js"]
```

## Testing Guidelines

### Unit Tests

```typescript
// TypeScript/Jest example
describe('User Service', () => {
  beforeEach(() => {
    // Setup
  });
  
  afterEach(() => {
    // Cleanup
  });
  
  it('should create a new user', async () => {
    const user = await createUser({
      email: 'test@example.com',
      name: 'Test User'
    });
    
    expect(user).toBeDefined();
    expect(user.email).toBe('test@example.com');
  });
  
  it('should handle duplicate email error', async () => {
    // Create first user
    await createUser({ email: 'test@example.com' });
    
    // Attempt duplicate
    await expect(
      createUser({ email: 'test@example.com' })
    ).rejects.toThrow('Email already exists');
  });
});
```

```python
# Python/pytest example
import pytest
from convex_manager import ConvexManager

@pytest.fixture
def manager():
    """Create test manager instance."""
    return ConvexManager("http://127.0.0.1:3210", "test-key")

def test_query_users(manager):
    """Test querying users."""
    users = manager.query("users:list", {"limit": 10})
    assert isinstance(users, list)
    assert len(users) <= 10

def test_invalid_query(manager):
    """Test error handling for invalid queries."""
    with pytest.raises(Exception) as exc_info:
        manager.query("invalid:function")
    assert "not found" in str(exc_info.value).lower()
```

### Integration Tests

```bash
# Run integration test suite
./scripts/integration_tests.sh

# Test specific components
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

### Performance Tests

```python
# Load testing example
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor

async def load_test(num_requests: int = 1000):
    """Run load test against API."""
    start = time.time()
    
    async def make_request():
        # Make API request
        pass
    
    tasks = [make_request() for _ in range(num_requests)]
    await asyncio.gather(*tasks)
    
    duration = time.time() - start
    print(f"Completed {num_requests} requests in {duration:.2f}s")
    print(f"RPS: {num_requests / duration:.2f}")
```

## Documentation

### Documentation Standards

1. **README Updates**
   - Keep examples current
   - Update feature list
   - Maintain compatibility matrix

2. **API Documentation**
   - Document all endpoints
   - Include request/response examples
   - Note authentication requirements

3. **Code Comments**
   - Explain "why" not "what"
   - Document complex algorithms
   - Include usage examples

4. **Changelog**
   - Follow [Keep a Changelog](https://keepachangelog.com/) format
   - Group changes by type
   - Include breaking changes prominently

### Example Documentation

```markdown
## Feature: User Authentication

### Overview
JWT-based authentication with refresh tokens.

### Configuration
\```env
JWT_SECRET=your-secret-key
JWT_EXPIRATION=3600
\```

### Usage
\```typescript
// Login
const token = await auth.login(email, password);

// Verify token
const user = await auth.verify(token);
\```

### API Endpoints
- `POST /auth/login` - User login
- `POST /auth/refresh` - Refresh token
- `POST /auth/logout` - User logout
```

## Community

### Getting Help

- 📧 **Email**: walid@acceleate.com
- 💬 **Discussions**: Use GitHub Discussions for questions
- 🐛 **Issues**: Report bugs via GitHub Issues
- 📚 **Docs**: Check documentation first

### Recognition

Contributors are recognized in:
- README.md contributors section
- Release notes
- Annual contributor report

### Becoming a Maintainer

Active contributors may be invited to become maintainers based on:
- Quality and quantity of contributions
- Community involvement
- Understanding of project goals
- Commitment to project values

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Convex Self-Hosted Docker! Your efforts help make self-hosted Convex accessible to everyone.

**Questions?** Contact Walid Boudabbous at walid@acceleate.com