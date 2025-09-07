# Javascript Style Guide

## Functions

### Function Declarations

```javascript
function myFunction(param1, param2) {
  return param1 + param2;
}
```

### Nested Function Expressions

```javascript
function myFunction() {
  const myNestedFunction = () => {
    return 'Hello, world!';
  }

  return myNestedFunction();
}
```
