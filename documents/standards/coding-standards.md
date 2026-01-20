# Coding Standards

## General Principles

### Code Quality
- Write self-documenting code with clear intent
- Prefer explicit over implicit
- Follow the principle of least surprise
- Code should be easy to understand for a new team member
- Optimize for readability first, performance second

### Code Review Standards
- All code must be reviewed before merging
- Minimum one approval required
- Address all review comments before merging
- Use meaningful PR descriptions

## C# Coding Standards (.NET Core 9.0)

### Code Style
- Follow Microsoft C# coding conventions
- Use `.editorconfig` for consistent formatting
- Maximum line length: 120 characters (soft limit)
- Use 4 spaces for indentation (no tabs)
- Use `dotnet format` for code formatting

### Naming Conventions
- **Variables/Local**: `camelCase` (e.g., `userName`, `totalCount`)
- **Methods**: `PascalCase` (e.g., `GetUserById`, `CalculateTotal`)
- **Classes**: `PascalCase` (e.g., `UserService`, `DatabaseConnection`)
- **Interfaces**: `IPascalCase` (e.g., `IUserService`, `IDatabaseConnection`)
- **Constants**: `PascalCase` (e.g., `MaxRetries`, `DefaultTimeout`)
- **Private Fields**: `_camelCase` (e.g., `_userRepository`)
- **Properties**: `PascalCase` (e.g., `UserName`, `IsActive`)

### Using Statements
- Group using statements in this order:
  1. System namespaces
  2. Third-party namespaces
  3. Local application namespaces
- Use file-scoped namespaces (C# 10+)
- Sort using statements alphabetically within groups

```csharp
using System;
using System.Collections.Generic;
using System.Threading.Tasks;

using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

using ProjectName.Data;
using ProjectName.Models;
using ProjectName.Services;
```

### Type Definitions
- Use explicit types for clarity
- Use `var` only when type is obvious from right-hand side
- Use nullable reference types (C# 8+)
- Use record types for DTOs (C# 9+)
- Use generics for reusable code

```csharp
// Good - Explicit type
List<User> users = await _userRepository.GetAllAsync();

// Good - var when type is obvious
var user = await _userRepository.GetByIdAsync(userId);

// Good - Nullable reference types
public User? GetUser(int userId)
{
    return _users.FirstOrDefault(u => u.Id == userId);
}
```

### Method Definitions
- Use descriptive method names
- Keep methods focused on a single responsibility
- Maximum method length: 50 lines (aim for 20-30)
- Use XML documentation comments for public methods
- Document parameters and return values

```csharp
/// <summary>
/// Creates a new user.
/// </summary>
/// <param name="request">User creation request DTO</param>
/// <param name="tenantId">Tenant ID from authenticated context</param>
/// <returns>Created user DTO</returns>
/// <exception cref="ArgumentException">Thrown when email already exists</exception>
public async Task<UserDto> CreateUserAsync(CreateUserRequest request, int tenantId)
{
    // Implementation
}
```

### Async/Await
- Use `async Task` or `async Task<T>` for async methods
- Use `await` for all I/O operations
- Use `ConfigureAwait(false)` in library code
- Use `Task.WhenAll()` for concurrent operations
- Never use `.Result` or `.Wait()` on async methods

```csharp
public async Task<UserDto> GetUserDataAsync(int userId)
{
    var userTask = GetUserAsync(userId);
    var profileTask = GetProfileAsync(userId);
    
    await Task.WhenAll(userTask, profileTask);
    
    return new UserDto
    {
        User = await userTask,
        Profile = await profileTask
    };
}
```

### Error Handling
- Use specific exception types
- Create custom exceptions for business logic errors
- Always log errors with context (ILogger)
- Use try-catch blocks appropriately
- Don't catch generic `Exception` unless necessary
- Use ProblemDetails for API errors

```csharp
public class UserNotFoundException : Exception
{
    public UserNotFoundException(int userId) 
        : base($"User with ID {userId} was not found.")
    {
    }
}

public async Task<User> GetUserAsync(int userId)
{
    var user = await _context.Users.FindAsync(userId);
    if (user == null)
    {
        throw new UserNotFoundException(userId);
    }
    return user;
}
```

### Database Queries (Entity Framework Core)
- Use Entity Framework Core, avoid raw SQL
- Use LINQ methods: `.Where()`, `.Include()`, `.Select()`
- Use eager loading to avoid N+1 queries
- **Always filter by TenantId for multi-tenant data**
- Use transactions for related operations
- Never trust client-provided tenantId, use authenticated tenant

```csharp
// Good - Always filter by TenantId
var users = await _context.Users
    .Where(u => u.TenantId == tenantId && u.IsActive)
    .Include(u => u.Profile)
    .ToListAsync();

// Bad - Missing tenant filter (security risk!)
var users = await _context.Users.ToListAsync();

// Bad - Using client-provided tenantId
var users = await _context.Users
    .Where(u => u.TenantId == request.TenantId)  // NEVER trust client input
    .ToListAsync();
```

### Multi-Tenancy Patterns
- Always pass `tenantId` as parameter, never from request body
- Extract tenant from authenticated context (JWT/Claims)
- Use dependency injection for tenant context
- Validate tenant access in service layer

```csharp
// Good - Tenant from authenticated context
[HttpPost]
public async Task<ActionResult<ResourceDto>> CreateResource(
    CreateResourceRequest request,
    [FromServices] ICurrentTenant currentTenant)
{
    var resource = await _resourceService.CreateAsync(
        request, 
        currentTenant.Id  // From auth
    );
    return Ok(resource);
}

// Bad - Tenant from request body
[HttpPost]
public async Task<ActionResult<ResourceDto>> CreateResource(
    CreateResourceRequest request)  // Contains TenantId - DON'T DO THIS
{
    var resource = new Resource { TenantId = request.TenantId };  // Security risk!
    _context.Resources.Add(resource);
    await _context.SaveChangesAsync();
    return Ok(resource);
}
```

### ASP.NET Core Controllers
- Use dependency injection for services
- Return appropriate HTTP status codes (ActionResult<T>)
- Use DTOs for request/response models
- Handle exceptions and convert to HTTP responses
- Keep controllers thin, delegate to services
- Use [ApiController] attribute

```csharp
[ApiController]
[Route("api/v1/[controller]")]
public class UsersController : ControllerBase
{
    private readonly IUserService _userService;
    
    public UsersController(IUserService userService)
    {
        _userService = userService;
    }
    
    [HttpPost]
    [ProducesResponseType(typeof(UserDto), StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<UserDto>> CreateUser(
        CreateUserRequest request,
        [FromServices] ICurrentTenant currentTenant)
    {
        try
        {
            var user = await _userService.CreateAsync(request, currentTenant.Id);
            return CreatedAtAction(nameof(GetUser), new { id = user.Id }, user);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new ProblemDetails { Detail = ex.Message });
        }
    }
}
```

### Testing Standards
- Write tests for all business logic
- Use descriptive test names: `MethodName_Scenario_ExpectedResult`
- Follow AAA pattern: Arrange, Act, Assert
- Use xUnit, NUnit, or MSTest
- Use Moq or NSubstitute for mocking
- **Test tenant isolation** - ensure tenants cannot access each other's data

```csharp
[Fact]
public async Task CreateUser_ValidRequest_ReturnsCreatedUser()
{
    // Arrange
    var request = new CreateUserRequest { Name = "John", Email = "john@example.com" };
    var tenantId = 1;
    
    // Act
    var result = await _userService.CreateAsync(request, tenantId);
    
    // Assert
    Assert.NotNull(result);
    Assert.Equal("john@example.com", result.Email);
}

[Fact]
public async Task GetResources_TenantIsolation_ReturnsOnlyTenantResources()
{
    // Arrange
    var tenant1 = CreateTenant("tenant1");
    var tenant2 = CreateTenant("tenant2");
    var resource1 = CreateResource(tenant1.Id, "resource1");
    
    // Act
    var resources = await _resourceService.GetAllAsync(tenant2.Id);
    
    // Assert
    Assert.DoesNotContain(resources, r => r.Id == resource1.Id);
}
```

## TypeScript/JavaScript Coding Standards

### TypeScript Configuration
- Use strict mode: `"strict": true`
- Enable all strict type checking options
- Use `eslint` and `prettier` for formatting
- Maximum line length: 100 characters

### Naming Conventions
- **Variables/Functions**: `camelCase` (e.g., `userName`, `getUserById`)
- **Components**: `PascalCase` (e.g., `UserProfile`, `MatchCard`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `MAX_RETRIES`, `API_BASE_URL`)
- **Types/Interfaces**: `PascalCase` (e.g., `User`, `ApiResponse`)
- **Private**: Prefix with underscore `_privateMethod`
- **Files**: `kebab-case` for components, `camelCase` for utilities

### Type Definitions
- Use interfaces for object shapes
- Use types for unions, intersections, and aliases
- Avoid `any`, use `unknown` if type is truly unknown
- Use generic types for reusable components

```typescript
interface User {
  id: number;
  name: string;
  email: string;
  createdAt: Date;
}

type ApiResponse<T> = {
  data: T;
  status: number;
  message?: string;
};
```

### Function Definitions
- Use arrow functions for callbacks and short functions
- Use function declarations for exported functions
- Always specify return types
- Use default parameters when appropriate

```typescript
function getUserById(id: number): Promise<User> {
  return api.get(`/users/${id}`);
}

const formatDate = (date: Date): string => {
  return date.toISOString().split('T')[0];
};
```

### React Components
- Use functional components with hooks
- Use TypeScript for all components
- Extract props into interfaces
- Use `React.memo` for expensive components
- Keep components small and focused

```typescript
interface UserCardProps {
  user: User;
  onEdit?: (user: User) => void;
}

export const UserCard: React.FC<UserCardProps> = ({ user, onEdit }) => {
  return (
    <div className="user-card">
      <h3>{user.name}</h3>
      <p>{user.email}</p>
      {onEdit && <button onClick={() => onEdit(user)}>Edit</button>}
    </div>
  );
};
```

### Hooks
- Custom hooks should start with `use`
- Extract complex logic into custom hooks
- Use dependency arrays correctly
- Clean up effects properly

```typescript
function useUser(userId: number) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    getUserById(userId)
      .then(setUser)
      .finally(() => setLoading(false));
  }, [userId]);
  
  return { user, loading };
}
```

### API Client Setup
- Create centralized API client with axios
- Configure base URL from environment variables
- Add request interceptors for authentication
- Add response interceptors for error handling
- Type all API responses

```typescript
// lib/api.ts
import axios from 'axios';
import Cookies from 'js-cookie';

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL + '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add auth token
api.interceptors.request.use((config) => {
  const token = Cookies.get('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor - handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      Cookies.remove('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

### API Calls
- Use async/await for API calls
- Handle errors properly
- Use try-catch blocks
- Provide loading and error states
- Type all API responses
- Group API functions by feature

```typescript
// lib/api/users.ts
import api from './api';
import { User } from '@/types';

export const usersAPI = {
  getMe: async (): Promise<User> => {
    const response = await api.get<User>('/users/me');
    return response.data;
  },
  
  get: async (id: number): Promise<User> => {
    const response = await api.get<User>(`/users/${id}`);
    return response.data;
  },
  
  update: async (id: number, data: Partial<User>): Promise<User> => {
    const response = await api.put<User>(`/users/${id}`, data);
    return response.data;
  },
};
```

### Authentication Context
- Create auth context for global auth state
- Provide auth methods (login, logout, register)
- Handle token storage and retrieval
- Implement loading states

```typescript
// contexts/AuthContext.tsx
interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  register: (data: RegisterData) => Promise<void>;
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check auth on mount
    checkAuth();
  }, []);

  const login = async (email: string, password: string) => {
    const response = await authAPI.login({ email, password });
    Cookies.set('access_token', response.access_token);
    await checkAuth();
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, register }}>
      {children}
    </AuthContext.Provider>
  );
}
```

### Form Handling
- Use controlled components
- Implement validation
- Handle submission errors
- Show loading states

```typescript
function LoginForm() {
  const [formData, setFormData] = useState({ email: '', password: '' });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErrors({});
    
    try {
      await login(formData.email, formData.password);
    } catch (error) {
      setErrors({ submit: 'Invalid credentials' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        value={formData.email}
        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
      />
      {errors.email && <span>{errors.email}</span>}
      <button type="submit" disabled={loading}>
        {loading ? 'Logging in...' : 'Login'}
      </button>
    </form>
  );
}
```

### File Organization
- One component per file
- Co-locate related files (component + styles + tests)
- Use index files for clean imports
- Group by feature, not by type

```
components/
  user/
    UserCard.tsx
    UserCard.test.tsx
    UserCard.module.css
    index.ts
```

## Code Comments and Documentation

### Docstrings (Python)
- Use Google-style docstrings
- Document all public functions, classes, and methods
- Include parameter descriptions and return values
- Include examples for complex functions

```python
def calculate_total(items: List[Item], discount: float = 0.0) -> float:
    """
    Calculate the total price of items with optional discount.
    
    Args:
        items: List of items to calculate total for
        discount: Discount percentage (0.0 to 1.0)
    
    Returns:
        Total price after discount
    
    Raises:
        ValueError: If discount is not between 0 and 1
    
    Example:
        >>> items = [Item(price=10), Item(price=20)]
        >>> calculate_total(items, discount=0.1)
        27.0
    """
    pass
```

### Comments (TypeScript)
- Use JSDoc for function documentation
- Comment complex logic, not obvious code
- Explain "why", not "what"
- Keep comments up-to-date with code

```typescript
/**
 * Calculates the total price with discount applied.
 * @param items - Array of items to calculate total for
 * @param discount - Discount percentage (0 to 1)
 * @returns Total price after discount
 */
function calculateTotal(items: Item[], discount: number = 0): number {
  // Apply discount only if valid (prevents negative totals)
  if (discount < 0 || discount > 1) {
    throw new Error('Discount must be between 0 and 1');
  }
  // ... rest of implementation
}
```

## Version Control

### Commit Messages
- Use present tense: "Add feature" not "Added feature"
- Use imperative mood: "Fix bug" not "Fixed bug"
- First line: 50 characters or less
- Include detailed description if needed
- Reference issue numbers

```
Add user authentication endpoint

Implements JWT-based authentication with email/password.
Includes registration and login endpoints with OTP verification.

Fixes #123
```

### Branch Naming
- Use descriptive branch names
- Prefix with type: `feature/`, `bugfix/`, `hotfix/`, `refactor/`
- Include issue number if applicable

```
feature/user-authentication
bugfix/login-error-handling
hotfix/security-patch
refactor/api-structure
```

## Micro SaaS Specific Standards

### Tenant Isolation
- **CRITICAL**: Always filter queries by `tenant_id`
- Never trust client-provided `tenant_id`
- Extract tenant from authenticated context only
- Test tenant isolation in all tests

### Subscription and Usage
- Check subscription limits before operations
- Track usage for all billable operations
- Provide clear error messages when limits exceeded
- Support unlimited plans for enterprise tier

### API Key Management
- Generate secure API keys: `secrets.token_urlsafe(32)`
- Store API keys securely (hashed if possible)
- Never log or expose API keys
- Support API key rotation

### Payment Integration
- Verify Stripe webhook signatures
- Handle webhook idempotency
- Process subscription events asynchronously
- Handle payment failures gracefully

## Code Review Checklist

### Functionality
- [ ] Code works as intended
- [ ] Edge cases are handled
- [ ] Error handling is appropriate
- [ ] No hardcoded values

### Code Quality
- [ ] Follows naming conventions
- [ ] No code duplication
- [ ] Functions are small and focused
- [ ] Proper use of design patterns

### Testing
- [ ] Unit tests written and passing
- [ ] Edge cases are tested
- [ ] Test coverage is adequate
- [ ] Tenant isolation tests included

### Security
- [ ] No sensitive data exposed
- [ ] Input validation implemented
- [ ] Authentication/authorization correct
- [ ] SQL injection prevented
- [ ] **Tenant isolation enforced** (CRITICAL)
- [ ] API keys handled securely

### Performance
- [ ] No N+1 queries
- [ ] Proper use of caching
- [ ] Efficient algorithms
- [ ] Database queries optimized

### Micro SaaS Specific
- [ ] All queries filter by tenant_id
- [ ] Subscription limits checked
- [ ] Usage tracking implemented
- [ ] Rate limiting per tenant
- [ ] Payment integration tested
