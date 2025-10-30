# Exercises - Practice Problems with Solutions

Chapter-specific exercises to reinforce learning with complete solutions.

---

## 📝 Available Exercise Sets

### **Chapter 8: FastAPI Framework** (`chapter_08_exercises.md`)
**Difficulty:** Easy to Hard  
**Exercises:** 8 total

**Topics Covered:**
1. Basic endpoints (GET, path parameters)
2. Query parameters (calculator)
3. Pydantic models (book management)
4. Dependency injection (pagination)
5. Error handling (user management)
6. Background tasks (email simulation)
7. Complete CRUD API (blog posts)

**Skills Practiced:**
- Creating routes
- Request validation
- Error handling
- Dependency injection
- Pydantic models
- Background tasks

**Estimated Time:** 3-4 hours

---

### **Chapter 15: JWT Tokens - Deep Dive** (`chapter_15_exercises.md`)
**Difficulty:** Easy to Expert  
**Exercises:** 7 total

**Topics Covered:**
1. Token creation (basic JWT)
2. Token verification (error handling)
3. Access + refresh tokens (dual token pattern)
4. Token blacklist (Redis integration)
5. Refresh endpoint (complete flow)
6. Security headers (Bearer token extraction)
7. Complete auth flow (login, refresh, logout)

**Skills Practiced:**
- JWT creation and verification
- Token expiration handling
- Refresh token pattern
- Token revocation
- Security best practices
- Complete authentication flows

**Estimated Time:** 4-5 hours

---

### **Chapter 22: The 8-Level Hierarchical System** (`chapter_22_exercises.md`)
**Difficulty:** Easy to Expert  
**Exercises:** 6 total

**Topics Covered:**
1. Hierarchy understanding (8 levels explained)
2. Context structure (tracking position)
3. Permission inheritance (up the hierarchy)
4. Middleware context extraction (validation)
5. Flexible hierarchy (skipped levels)
6. Complete hierarchy system (CRUD + queries)

**Skills Practiced:**
- Hierarchical data modeling
- Context propagation
- Permission systems
- Middleware development
- Complex data structures
- System design

**Estimated Time:** 5-6 hours

---

## 📊 Exercise Statistics

| Chapter | Exercises | Difficulty Distribution | Total Time |
|---------|-----------|------------------------|------------|
| **8 - FastAPI** | 8 | 3 Easy, 3 Medium, 2 Hard | 3-4 hours |
| **15 - JWT** | 7 | 2 Easy, 3 Medium, 2 Hard | 4-5 hours |
| **22 - Hierarchy** | 6 | 1 Easy, 2 Medium, 3 Hard | 5-6 hours |
| **TOTAL** | 21 | 6 Easy, 8 Medium, 7 Hard | 12-15 hours |

---

## 🎯 How to Use These Exercises

### 1. **Learn by Doing**
```
Read Exercise → Try to Solve → Check Solution → Understand Why
```

### 2. **Progressive Difficulty**
- Start with Easy exercises to build confidence
- Progress to Medium for practical skills
- Challenge yourself with Hard exercises

### 3. **Don't Peek Too Soon!**
- Spend 15-30 minutes trying to solve before looking
- Solutions are in collapsible sections
- Learn more from struggling than from reading

### 4. **Modify and Extend**
- After completing exercise, add new features
- Change requirements slightly
- Combine multiple exercises

---

## 💡 Study Strategies

### **For Each Exercise:**

1. **Read Requirements Carefully**
   - Understand what you need to build
   - Note all requirements
   - Plan your approach

2. **Try Without Solution**
   - Spend minimum 15 minutes attempting
   - Write actual code, don't just think
   - Test your implementation

3. **Compare with Solution**
   - Check for correctness
   - Look for better approaches
   - Understand differences

4. **Extend the Exercise**
   - Add error handling
   - Add tests
   - Add new features

### **Study Schedule:**

**Week 1:**
- Day 1-2: Chapter 8 exercises (Easy + Medium)
- Day 3: Chapter 8 exercises (Hard)
- Day 4: Review and extend

**Week 2:**
- Day 1-2: Chapter 15 exercises (Easy + Medium)
- Day 3: Chapter 15 exercises (Hard)
- Day 4: Review and extend

**Week 3:**
- Day 1-2: Chapter 22 exercises (Easy + Medium)
- Day 3-4: Chapter 22 exercises (Hard)
- Day 5: Review all

---

## 🧪 Testing Your Solutions

Always test your code:

```python
# Manual testing
if __name__ == "__main__":
    # Test your function
    result = your_function(test_input)
    assert result == expected_output
    print("✅ Test passed!")

# With pytest
def test_your_function():
    result = your_function(test_input)
    assert result == expected_output
```

---

## 📚 Exercise to Chapter Mapping

Exercises reinforce concepts from these chapters:

### **FastAPI Exercises (Ch. 8)**
- **Related:** Chapters 2, 7, 8
- **Prerequisites:** Basic Python, HTTP knowledge
- **Builds toward:** Complete REST APIs

### **JWT Exercises (Ch. 15)**
- **Related:** Chapters 4, 15, 16
- **Prerequisites:** FastAPI basics, authentication concepts
- **Builds toward:** Secure authentication systems

### **Hierarchy Exercises (Ch. 22)**
- **Related:** Chapters 9, 10, 13, 22
- **Prerequisites:** Multi-tenant concepts, middleware
- **Builds toward:** Enterprise RBAC systems

---

## 🎓 Learning Outcomes

After completing all exercises, you will be able to:

### **FastAPI Mastery**
✅ Build complete REST APIs  
✅ Handle validation and errors  
✅ Use dependency injection  
✅ Implement background tasks  
✅ Create production-ready endpoints  

### **Authentication Expertise**
✅ Implement JWT authentication  
✅ Handle token refresh flows  
✅ Revoke tokens securely  
✅ Extract and validate tokens  
✅ Build complete auth systems  

### **System Design Skills**
✅ Design hierarchical systems  
✅ Implement permission inheritance  
✅ Build middleware pipelines  
✅ Handle complex data structures  
✅ Create enterprise-grade RBAC  

---

## 💪 Challenge Yourself

### **After Completing Exercises:**

1. **Combine Concepts**
   - Build API with auth + multi-tenant + hierarchy
   - Implement all patterns together

2. **Build Real Projects**
   - Todo app with auth
   - Multi-tenant blog platform
   - Enterprise project management system

3. **Optimize and Improve**
   - Add caching
   - Implement rate limiting
   - Add comprehensive logging
   - Write complete test suites

---

## 📈 Track Your Progress

Create a checklist:

```
FastAPI Framework (Chapter 8):
□ Exercise 1: Basic Endpoint
□ Exercise 2: Path Parameters
□ Exercise 3: Query Parameters
□ Exercise 4: Pydantic Models
□ Exercise 5: Dependency Injection
□ Exercise 6: Error Handling
□ Exercise 7: Background Tasks
□ Exercise 8: Complete CRUD API

JWT Tokens (Chapter 15):
□ Exercise 1: Token Creation
□ Exercise 2: Token Verification
□ Exercise 3: Access + Refresh
□ Exercise 4: Token Blacklist
□ Exercise 5: Refresh Endpoint
□ Exercise 6: Security Headers
□ Exercise 7: Complete Auth Flow

Hierarchical System (Chapter 22):
□ Exercise 1: Hierarchy Understanding
□ Exercise 2: Context Structure
□ Exercise 3: Permission Inheritance
□ Exercise 4: Middleware Context
□ Exercise 5: Flexible Hierarchy
□ Exercise 6: Complete System
```

---

## 🎯 Next Steps

**More exercises coming for:**
- Chapter 9: Multi-Tenant Architecture
- Chapter 18: Async Python Programming
- Chapter 19: WebSocket Architecture
- Chapter 26: Building PHTN Middleware

**Want more practice?**
- Check out code examples in `../code_examples/`
- Build projects combining multiple chapters
- Contribute your own exercises!

---

**Total Exercises: 21**  
**Total Practice Time: 12-15 hours**  
**Completion Rate: 100% = Mastery**

These exercises will transform your understanding from theoretical to practical!
