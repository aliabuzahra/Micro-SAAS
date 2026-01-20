# Style Guide

## C# Style Guide (.NET Core 9.0)

### Code Formatting

#### Indentation
- Use 4 spaces per indentation level
- Never mix tabs and spaces
- Use braces for all control structures

```csharp
// Good
public async Task<UserDto> GetUserAsync(int userId)
{
    var user = await _userRepository.GetByIdAsync(userId);
    if (user == null)
    {
        throw new UserNotFoundException(userId);
    }
    return _mapper.Map<UserDto>(user);
}

// Bad
public async Task<UserDto> GetUserAsync(int userId) {
    var user = await _userRepository.GetByIdAsync(userId);
    if (user == null) throw new UserNotFoundException(userId);
    return _mapper.Map<UserDto>(user);
}
```

#### Line Length
- Maximum 120 characters per line
- Break long lines at logical points
- Align continuation lines

```csharp
// Good
var result = await _service.CreateAsync(
    request,
    tenantId,
    cancellationToken
);

// Bad
var result = await _service.CreateAsync(request, tenantId, cancellationToken);
```

#### Blank Lines
- One blank line between methods in a class
- One blank line between using groups
- Use blank lines to separate logical sections

```csharp
using System;
using System.Threading.Tasks;

using Microsoft.AspNetCore.Mvc;

using ProjectName.Data;
using ProjectName.Models;

namespace ProjectName.Services
{
    public class UserService : IUserService
    {
        private readonly IUserRepository _userRepository;
        
        public UserService(IUserRepository userRepository)
        {
            _userRepository = userRepository;
        }
        
        public async Task<UserDto> GetUserAsync(int userId)
        {
            // Implementation
        }
        
        public async Task<UserDto> CreateUserAsync(CreateUserRequest request)
        {
            // Implementation
        }
    }
}
```

#### Using Statements
- Group using statements: System, Third-party, Local
- Use file-scoped namespaces (C# 10+)
- Sort alphabetically within groups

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

### Naming Conventions

#### Variables and Methods
```csharp
// Good
var userName = "John";
var totalCount = 100;
public async Task<UserDto> GetUserByIdAsync(int userId)
{
    // Implementation
}

// Bad
var UserName = "John";
var total_count = 100;
public async Task<UserDto> getUserById(int userId)
{
    // Implementation
}
```

#### Classes and Interfaces
```csharp
// Good
public class UserService : IUserService
{
    // Implementation
}

public interface IUserRepository
{
    // Interface members
}

// Bad
public class userService
{
    // Implementation
}

public interface UserRepository
{
    // Interface members
}
```

#### Constants
```csharp
// Good
public const int MaxRetries = 3;
public const int DefaultTimeout = 30;
public const string ApiBaseUrl = "https://api.example.com";

// Bad
public const int max_retries = 3;
public const int defaultTimeout = 30;
public const string api_base_url = "https://api.example.com";
```

### String Formatting
- Use string interpolation for string formatting (C# 6+)
- Use `string.Format()` for complex formatting
- Use `StringBuilder` for multiple concatenations

```csharp
// Good
var name = "John";
var message = $"Hello, {name}!";
var errorMsg = $"User {userId} not found";

// Acceptable (for complex formatting)
var template = "User {0} has {1} items";
var message = string.Format(template, user.Name, items.Count);
```

### Method Design

#### Method Length
- Keep methods under 50 lines
- Aim for 20-30 lines when possible
- Extract complex logic into separate methods

#### Parameters
- Maximum 5 parameters per method
- Use DTOs or record types for many parameters
- Use named arguments for clarity

```csharp
// Good
public async Task<UserDto> CreateUserAsync(CreateUserRequest request, int tenantId)
{
    // Implementation
}

// Bad
public async Task<UserDto> CreateUserAsync(
    string name, 
    string email, 
    string password, 
    string city, 
    string phone, 
    string address, 
    int tenantId)
{
    // Implementation
}
```

#### Return Values
- Be consistent with return types
- Return `null` explicitly when appropriate
- Use tuples for multiple return values (C# 7+)

```csharp
// Good
public async Task<User?> GetUserAsync(int userId)
{
    return await _context.Users.FindAsync(userId);
}

public async Task<(int Count, List<string> Processed)> ProcessDataAsync(List<string> data)
{
    var count = data.Count;
    var processed = data.Select(d => d.ToUpper()).ToList();
    return (count, processed);
}
```

### Error Handling

#### Exception Handling
```csharp
// Good
try
{
    var user = await GetUserAsync(userId);
    if (user == null)
    {
        throw new UserNotFoundException(userId);
    }
    return user;
}
catch (UserNotFoundException ex)
{
    _logger.LogError(ex, "User {UserId} not found", userId);
    throw;
}
catch (Exception ex)
{
    _logger.LogError(ex, "Unexpected error getting user {UserId}", userId);
    throw new InternalServerException("An error occurred while processing your request", ex);
}

// Bad
try
{
    var user = await GetUserAsync(userId);
}
catch
{
    // Silent failure
}
```

### ASP.NET Core Specific

#### Controller Definitions
```csharp
// Good
[ApiController]
[Route("api/v1/[controller]")]
[Produces("application/json")]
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
        var user = await _userService.CreateAsync(request, currentTenant.Id);
        return CreatedAtAction(nameof(GetUser), new { id = user.Id }, user);
    }
}

// Bad
[Route("api/users")]
public class UsersController : Controller
{
    [HttpPost]
    public async Task<object> CreateUser(object request)
    {
        // Implementation
    }
}
```

#### Dependency Injection
```csharp
// Good - Constructor injection
public class UserService : IUserService
{
    private readonly IUserRepository _userRepository;
    private readonly ILogger<UserService> _logger;
    
    public UserService(
        IUserRepository userRepository,
        ILogger<UserService> logger)
    {
        _userRepository = userRepository;
        _logger = logger;
    }
}

// Registration in Program.cs
builder.Services.AddScoped<IUserService, UserService>();
builder.Services.AddScoped<IUserRepository, UserRepository>();
```

## TypeScript/JavaScript Style Guide

### Code Formatting

#### Indentation
- Use 2 spaces for indentation
- Use consistent indentation throughout

```typescript
// Good
function getUser(id: number): User {
  const user = users.find(u => u.id === id);
  if (!user) {
    throw new Error('User not found');
  }
  return user;
}
```

#### Line Length
- Maximum 100 characters per line
- Break long lines at logical points

```typescript
// Good
const result = someLongFunctionName(
  param1,
  param2,
  param3
);

// Bad
const result = someLongFunctionName(param1, param2, param3);
```

#### Semicolons
- Always use semicolons
- Consistent with project style

```typescript
// Good
const name = "John";
const age = 30;

// Bad
const name = "John"
const age = 30
```

### Naming Conventions

#### Variables and Functions
```typescript
// Good
const userName = "John";
const totalCount = 100;

function getUserById(userId: number): User {
  return users.find(u => u.id === userId);
}

// Bad
const user_name = "John";
const TotalCount = 100;

function GetUserById(user_id: number): User {
  return users.find(u => u.id === user_id);
}
```

#### Components
```typescript
// Good
export const UserProfile: React.FC<UserProfileProps> = ({ user }) => {
  return <div>{user.name}</div>;
};

// Bad
export const userProfile = ({ user }) => {
  return <div>{user.name}</div>;
};
```

#### Constants
```typescript
// Good
const MAX_RETRIES = 3;
const API_BASE_URL = "https://api.example.com";

// Bad
const maxRetries = 3;
const apiBaseUrl = "https://api.example.com";
```

### Type Definitions

#### Interfaces vs Types
- Use `interface` for object shapes
- Use `type` for unions, intersections, and aliases

```typescript
// Good
interface User {
  id: number;
  name: string;
  email: string;
}

type UserStatus = "active" | "inactive" | "pending";
type UserWithStatus = User & { status: UserStatus };

// Bad
type User = {
  id: number;
  name: string;
  email: string;
};
```

### React Components

#### Component Structure
```typescript
// Good
import React, { useState, useEffect } from 'react';
import { User } from '@/types';

interface UserCardProps {
  user: User;
  onEdit?: (user: User) => void;
}

export const UserCard: React.FC<UserCardProps> = ({ user, onEdit }) => {
  const [isEditing, setIsEditing] = useState(false);

  const handleEdit = () => {
    setIsEditing(true);
    onEdit?.(user);
  };

  return (
    <div className="user-card">
      <h3>{user.name}</h3>
      <p>{user.email}</p>
      {onEdit && (
        <button onClick={handleEdit}>Edit</button>
      )}
    </div>
  );
};
```

#### Hooks
```typescript
// Good
function useUser(userId: number) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchUser() {
      try {
        setLoading(true);
        const data = await getUserById(userId);
        if (!cancelled) {
          setUser(data);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err as Error);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    fetchUser();

    return () => {
      cancelled = true;
    };
  }, [userId]);

  return { user, loading, error };
}
```

### Async/Await

#### Error Handling
```typescript
// Good
async function fetchUsers(): Promise<User[]> {
  try {
    const response = await api.get<User[]>('/users');
    return response.data;
  } catch (error) {
    console.error('Failed to fetch users:', error);
    throw error;
  }
}

// Bad
async function fetchUsers() {
  const response = await api.get('/users');
  return response.data;  // No error handling
}
```

### File Organization

#### Import Order
```typescript
// React
import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

// Third-party libraries
import axios from 'axios';
import { format } from 'date-fns';

// Local imports - absolute paths
import { User } from '@/types';
import { api } from '@/services/api';
import { useAuth } from '@/contexts/AuthContext';

// Relative imports
import { UserCard } from './UserCard';
import styles from './UserList.module.css';
```

### React Router Patterns

#### Route Configuration
```typescript
// App.tsx - Route configuration
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ProtectedRoute } from '@/components/ProtectedRoute';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
```

#### Protected Routes
```typescript
// components/ProtectedRoute.tsx
import { Navigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';

export function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();

  if (loading) {
    return <div>Loading...</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
}
```

## CSS/Styling

### Tailwind CSS (Preferred)
- Use Tailwind utility classes
- Extract repeated patterns into components
- Use `@apply` sparingly

```tsx
// Good
<div className="flex items-center justify-between p-4 bg-white rounded-lg shadow-md">
  <h2 className="text-xl font-semibold text-gray-800">User Profile</h2>
  <button className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600">
    Edit
  </button>
</div>
```

### CSS Modules (When Needed)
- Use CSS Modules for component-specific styles
- Use camelCase for class names
- Keep styles co-located with components

```css
/* UserCard.module.css */
.userCard {
  padding: 1rem;
  border-radius: 0.5rem;
  background-color: white;
}

.userName {
  font-size: 1.25rem;
  font-weight: 600;
  color: #1f2937;
}
```

## Code Organization

### File Structure
```
app/
├── api/
│   └── v1/
│       ├── endpoints/
│       │   ├── users.py
│       │   └── matches.py
│       └── api.py
├── core/
│   ├── config.py
│   ├── database.py
│   └── security.py
├── models/
│   ├── user.py
│   └── match.py
└── schemas/
    ├── user.py
    └── match.py
```

### Module Organization
- One class per file (when possible)
- Related functions in the same module
- Clear separation of concerns
- Use `__init__.py` for clean imports

## Micro SaaS Style Patterns

### Tenant Context in Functions
```python
# Good - Explicit tenant_id parameter
def create_resource(
    tenant_id: int,
    resource_data: ResourceCreate,
    db: Session
) -> Resource:
    resource = Resource(tenant_id=tenant_id, **resource_data.dict())
    db.add(resource)
    db.commit()
    return resource

# Bad - Tenant from request data
def create_resource(resource_data: ResourceCreate, db: Session) -> Resource:
    resource = Resource(tenant_id=resource_data.tenant_id)  # Security risk!
    db.add(resource)
    db.commit()
    return resource
```

### Subscription and Usage Checks
```python
# Good - Check limits before operation
def create_queue(tenant_id: int, queue_data: QueueCreate, db: Session) -> Queue:
    usage_service = UsageService(db)
    
    # Check limit first
    is_allowed, error = usage_service.check_limit(
        tenant_id, UsageMetricType.QUEUE_CREATED
    )
    if not is_allowed:
        raise ValueError(error)
    
    # Create resource
    queue = Queue(tenant_id=tenant_id, **queue_data.dict())
    db.add(queue)
    db.commit()
    
    # Track usage
    usage_service.track_usage(tenant_id, UsageMetricType.QUEUE_CREATED)
    
    return queue
```

### API Key Generation
```python
# Good - Secure API key generation
import secrets

def generate_api_key() -> str:
    """Generate a secure API key."""
    return secrets.token_urlsafe(32)  # 32 bytes = 43 characters URL-safe

# Bad - Insecure key generation
import random
import string

def generate_api_key() -> str:
    return ''.join(random.choices(string.ascii_letters + string.digits, k=32))
```

## Best Practices Summary

### Python
- ✅ Use type hints everywhere
- ✅ Follow PEP 8
- ✅ Use f-strings for formatting
- ✅ Keep functions small and focused
- ✅ Use async/await for I/O
- ✅ Document with docstrings
- ✅ **Always filter by tenant_id** (CRITICAL for Micro SaaS)

### TypeScript
- ✅ Use strict mode
- ✅ Avoid `any` type
- ✅ Use interfaces for object shapes
- ✅ Extract logic into custom hooks
- ✅ Handle errors properly
- ✅ Use functional components

### General
- ✅ Write self-documenting code
- ✅ Keep functions under 50 lines
- ✅ Use meaningful names
- ✅ Comment complex logic
- ✅ Follow consistent formatting
- ✅ Review code before merging

### Micro SaaS Specific
- ✅ Always filter queries by tenant_id
- ✅ Extract tenant from authenticated context
- ✅ Check subscription limits before operations
- ✅ Track usage for billable operations
- ✅ Generate secure API keys
- ✅ Test tenant isolation
