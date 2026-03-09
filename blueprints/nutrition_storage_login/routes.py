from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from models import User, UserProfile
from database import db
import random
import string
from io import BytesIO
from flask import make_response
from datetime import datetime, date
from sqlalchemy import func

# 创建蓝图实例
nutrition_storage_login_bp = Blueprint('nutrition_storage_login', __name__,
                                       template_folder='templates')

# 图形验证码相关函数
def generate_captcha_text(length=4):
    """生成随机验证码文本"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def generate_captcha_image(text):
    """生成简单的验证码图片"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # 创建图片
        width, height = 120, 40
        image = Image.new('RGB', (width, height), color=(255, 255, 255))
        draw = ImageDraw.Draw(image)
        
        # 尝试使用系统字体，如果失败则使用默认字体
        try:
            # 尝试使用常见的系统字体
            font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
        except:
            font = ImageFont.load_default()
        
        # 绘制验证码文本
        x_offset = 10
        for char in text:
            # 随机颜色
            color = (random.randint(0, 150), random.randint(0, 150), random.randint(0, 150))
            # 随机位置
            y_offset = random.randint(5, 10)
            draw.text((x_offset, y_offset), char, font=font, fill=color)
            x_offset += 25
        
        # 添加干扰线
        for _ in range(5):
            x1 = random.randint(0, width)
            y1 = random.randint(0, height)
            x2 = random.randint(0, width)
            y2 = random.randint(0, height)
            draw.line([(x1, y1), (x2, y2)], fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)), width=1)
        
        # 添加干扰点
        for _ in range(50):
            x = random.randint(0, width)
            y = random.randint(0, height)
            draw.point((x, y), fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
        
        # 保存图片到内存
        img_buffer = BytesIO()
        image.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        return img_buffer
    except Exception as e:
        print(f"生成验证码图片失败: {e}")
        # 如果PIL不可用，返回简单的文本
        return None


@nutrition_storage_login_bp.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'GET':
        return render_template('login.html')
    
    elif request.method == 'POST':
        email = request.form.get('email', '')
        passwd = request.form.get('passwd', '')
        
        # 验证必填字段
        if not email:
            return render_template('login.html', error='请输入邮箱地址')
        if not passwd:
            return render_template('login.html', error='请输入密码')
        
        # 查询用户
        try:
            user = User.query.filter_by(email=email).first()
        except Exception as e:
            return render_template('login.html', error=f'数据库连接错误: {str(e)}')
        
        if not user:
            return render_template('login.html', error='邮箱或密码错误')
        
        # 验证密码（注意：实际应该使用密码哈希比较）
        if user.passwd != passwd:
            return render_template('login.html', error='邮箱或密码错误')
        
        # 登录成功，设置 session
        session['user_id'] = user.user_id
        session['username'] = user.username
        session['email'] = user.email
        
        # 跳转到首页（避免依赖 family_management 路由）
        return redirect(url_for('generate_plan.generate_plan'))


@nutrition_storage_login_bp.route('/enroll', methods=['GET', 'POST'])
def enroll():
    """注册页面"""
    if request.method == 'GET':
        # 生成验证码并存储到session
        captcha_text = generate_captcha_text()
        session['captcha'] = captcha_text
        return render_template('enroll.html', captcha_text=captcha_text)
    
    elif request.method == 'POST':
        email = request.form.get('email', '')
        passwd = request.form.get('passwd')
        # 如果用户名为空，使用邮箱前缀作为默认用户名
        username_input = request.form.get('username', '').strip()
        username = username_input if username_input else (email.split('@')[0] if email else 'user')
        gender = request.form.get('gender', 'other')  # 默认值
        date_of_birth = request.form.get('date_of_birth', '2000-01-01')  # 默认值
        captcha = request.form.get('captcha', '').upper()
        
        # 验证必填字段
        if not email:
            return render_template('enroll.html', error='邮箱地址不能为空')
        if not passwd:
            return render_template('enroll.html', error='密码不能为空')
        if not username:
            return render_template('enroll.html', error='用户名不能为空')
        
        # 验证验证码
        if not captcha or captcha != session.get('captcha', '').upper():
            return render_template('enroll.html', error='验证码错误，请重新输入')
        
        # 清除已使用的验证码
        session.pop('captcha', None)
        
        # 检查邮箱是否已存在
        if User.query.filter_by(email=email).first():
            return render_template('enroll.html', error='该邮箱已被注册')
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            return render_template('enroll.html', error='该用户名已被使用，请更换')
        
        # 创建新用户
        # 解析出生日期
        try:
            dob = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            dob = datetime(2000, 1, 1).date()
        
        new_user = User(
            username=username,
            passwd=passwd,
            email=email,
            gender=gender,
            date_of_birth=dob,
            created_at=datetime.now()
        )
        db.session.add(new_user)
        db.session.commit()
        
        # 创建用户档案
        # 获取当前最大的 user_profile_id
        try:
            max_profile_id = db.session.query(func.max(UserProfile.user_profile_id)).scalar()
            next_profile_id = (max_profile_id + 1) if max_profile_id else 1
        except Exception as e:
            print(f"获取 user_profile_id 失败: {e}")
            next_profile_id = 1
        
        user_profile = UserProfile(
            user_profile_id=next_profile_id,  # 手动指定主键
            user_id=new_user.user_id,
            dietary_preference='balanced',  # 默认值
            exercise_preference='moderate',  # 默认值
            medical_history='',
            allergies='none',
            smoking_status='never',
            alcohol_consumption='none',
            medications='',
            height=170,  # 默认值
            weight=65,  # 默认值
            bmi=22.5,  # 默认值
            chronic_conditions='',
            created_at=datetime.now(),
            updated_at=None
        )
        db.session.add(user_profile)
        db.session.commit()
        
        return redirect(url_for('nutrition_storage_login.login'))


@nutrition_storage_login_bp.route('/captcha')
def captcha():
    """生成验证码图片"""
    captcha_text = generate_captcha_text()
    session['captcha'] = captcha_text
    
    img_buffer = generate_captcha_image(captcha_text)
    
    if img_buffer:
        response = make_response(img_buffer.getvalue())
        response.headers['Content-Type'] = 'image/png'
        # 禁用缓存，确保每次请求都生成新验证码
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    else:
        # 如果图片生成失败，返回简单的文本验证码
        return jsonify({'captcha': captcha_text})


@nutrition_storage_login_bp.route('/logout')
def logout():
    """退出登录"""
    session.clear()
    return redirect(url_for('nutrition_storage_login.login'))
