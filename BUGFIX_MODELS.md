# 🔧 Bug修复 - models.py 导入错误

## 问题描述

**错误信息**：
```
ImportError: cannot import name 'User' from 'models'. Did you mean: 'Users'?
```

**原因**：
原有项目的蓝图文件中使用的是 `User`（单数）导入：
```python
from models import User, UserProfile, PhysiologicalIndicators
```

但我创建的 `models.py` 中使用的是 `Users`（复数）类名：
```python
class Users(db.Model):
    ...
```

## ✅ 解决方案

已在 `models.py` 文件末尾添加向后兼容别名：

```python
# 为了兼容原有项目的导入语句，添加以下别名

# 原有项目使用的是 User（单数），现在指向 Users（复数）
User = Users
```

这样原有的导入语句可以正常工作，无需修改原有的蓝图文件。

## 🚀 现在可以正常运行了

重新启动应用：

```bash
py app.py
```

或者：

```bash
python app.py
```

应该可以正常启动了！

## 📝 注意事项

这个修复确保了：
1. ✅ 原有功能不受影响（导入 `User` 仍然有效）
2. ✅ 新功能可以使用（`Users` 类仍然存在）
3. ✅ 两种方式都可以使用：
   - `from models import User` （原有代码）
   - `from models import Users` （新代码）

## 🔍 如果还有其他导入错误

如果遇到其他类似的导入错误，请告诉我错误的详细信息，我会继续添加兼容别名。

---

**修复完成！现在应该可以正常启动了。** 🎉
