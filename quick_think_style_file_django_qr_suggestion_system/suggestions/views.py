# import qrcode
# import io
# import base64
# from django.shortcuts import render, redirect
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.utils import timezone
# from django.conf import settings
# from .models import Suggestion
# from django.contrib.auth import login, authenticate
# from django.contrib.auth.decorators import login_required
#
# def generate_qr_code(url):
#     """生成二维码并返回base64编码"""
#     qr = qrcode.QRCode(
#         version=1,
#         error_correction=qrcode.constants.ERROR_CORRECT_L,
#         box_size=10,
#         border=4,
#     )
#     qr.add_data(url)
#     qr.make(fit=True)
#
#     img = qr.make_image(fill_color="black", back_color="white")
#     buffer = io.BytesIO()
#     img.save(buffer, format='PNG')
#     buffer.seek(0)
#
#     return base64.b64encode(buffer.getvalue()).decode()
#
# def index(request):
#     """主页显示二维码"""
#     # 获取完整的提交建议URL
#     submit_url = request.build_absolute_uri('/submit/')
#
#     # 生成二维码
#     qr_code_base64 = generate_qr_code(submit_url)
#
#     context = {
#         'qr_code': qr_code_base64,
#         'submit_url': submit_url,
#     }
#     return render(request, 'suggestions/index.html', context)
#
# def submit_suggestion(request):
#     """提交建议页面"""
#     if request.method == 'POST':
#         content = request.POST.get('content', '').strip()
#         category = request.POST.get('category', 'general')
#
#         if content:
#             # 获取客户端信息（匿名化处理，不记录个人身份信息）
#             ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')
#             user_agent = request.META.get('HTTP_USER_AGENT', '')
#
#             # 创建建议记录
#             suggestion = Suggestion(
#                 content=content,
#                 category=category,
#                 ip_address=ip_address,
#                 user_agent=user_agent
#             )
#             suggestion.save()
#
#             return render(request, 'suggestions/success.html')
#
#     return render(request, 'suggestions/submit_suggestion.html')
#
# def admin_login(request):
#     """管理员登录"""
#     if request.method == 'POST':
#         password = request.POST.get('password')
#         if password == settings.ADMIN_PASSWORD:
#             # 简单认证，生产环境建议使用Django的认证系统
#             request.session['admin_logged_in'] = True
#             return redirect('admin_dashboard')
#
#     return render(request, 'suggestions/admin/login.html')
#
# @login_required
# def admin_dashboard(request):
#     """管理员仪表板"""
#     suggestions = Suggestion.objects.all().order_by('-submitted_at')
#
#     # 统计信息
#     total_count = suggestions.count()
#     category_stats = {}
#     for category in Suggestion.CATEGORY_CHOICES:
#         category_stats[category[0]] = suggestions.filter(category=category[0]).count()
#
#     context = {
#         'suggestions': suggestions,
#         'total_count': total_count,
#         'category_stats': category_stats,
#     }
#     return render(request, 'suggestions/admin/dashboard.html', context)
#
# def admin_logout(request):
#     """管理员登出"""
#     request.session.flush()
#     return redirect('index')
import qrcode
import io
import base64
import socket
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.conf import settings
from .models import Suggestion
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required


def get_local_ip():
    """获取本机在局域网中的真实IP地址"""
    try:
        # 方法1: 通过连接外部地址获取本机IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        try:
            # 方法2: 通过主机名获取
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            if not ip.startswith('127.'):
                return ip
        except:
            pass
    return "127.0.0.1"


def generate_qr_code(url, qr_size=12, qr_border=6):
    """生成高质量二维码，提高可扫描性"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,  # 高容错率
        box_size=qr_size,
        border=qr_border,
    )
    qr.add_data(url)
    qr.make(fit=True)

    # 生成更清晰的二维码图片
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format='PNG', optimize=True)
    buffer.seek(0)

    return base64.b64encode(buffer.getvalue()).decode()


def get_network_submit_url(request):
    """获取手机可访问的提交URL"""
    # 获取本机IP地址
    local_ip = get_local_ip()

    # 获取服务器端口
    server_port = request.META.get('SERVER_PORT', '8000')

    # 构建网络可访问的URL
    if local_ip != "127.0.0.1":
        return f"http://{local_ip}:{server_port}/submit/"
    else:
        # 如果无法获取局域网IP，使用请求的host（可能需要用户手动配置）
        host = request.get_host()
        if '127.0.0.1' in host or 'localhost' in host:
            # 提示用户需要配置正确的host
            return None
        return f"http://{host}/submit/"


def index(request):
    """主页显示二维码 - 修复版"""
    # 获取网络可访问的URL
    network_url = get_network_submit_url(request)
    local_url = request.build_absolute_uri('/submit/')

    # 获取本机IP用于显示
    local_ip = get_local_ip()

    context = {
        'local_url': local_url,
        'local_ip': local_ip,
        'server_port': request.META.get('SERVER_PORT', '8000'),
    }

    if network_url:
        # 生成网络访问的二维码
        context['network_qr_code'] = generate_qr_code(network_url)
        context['network_url'] = network_url
        context['qr_type'] = 'network'
    else:
        # 无法获取网络IP，使用本地URL但显示警告
        context['qr_code'] = generate_qr_code(local_url)
        context['qr_type'] = 'local'
        context['warning'] = '无法自动获取网络地址，二维码可能无法在手机上访问'

    return render(request, 'suggestions/index.html', context)


def submit_suggestion(request):
    """提交建议页面"""
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        category = request.POST.get('category', 'general')

        if content:
            # 获取客户端信息
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip_address = x_forwarded_for.split(',')[0]
            else:
                ip_address = request.META.get('REMOTE_ADDR')

            user_agent = request.META.get('HTTP_USER_AGENT', '')

            # 创建建议记录
            suggestion = Suggestion(
                content=content,
                category=category,
                ip_address=ip_address,
                user_agent=user_agent
            )
            suggestion.save()

            return render(request, 'suggestions/success.html')

    return render(request, 'suggestions/submit_suggestion.html')


def admin_login(request):
    """管理员登录"""
    if request.method == 'POST':
        password = request.POST.get('password')
        if password == getattr(settings, 'ADMIN_PASSWORD', 'admin123'):
            request.session['admin_logged_in'] = True
            return redirect('admin_dashboard')

    return render(request, 'suggestions/admin/login.html')


def admin_dashboard(request):
    """管理员仪表板"""
    if not request.session.get('admin_logged_in'):
        return redirect('admin_login')

    suggestions = Suggestion.objects.all().order_by('-submitted_at')

    # 统计信息
    total_count = suggestions.count()
    category_stats = {}
    for category_value, category_name in Suggestion.CATEGORY_CHOICES:
        category_stats[category_value] = suggestions.filter(category=category_value).count()

    context = {
        'suggestions': suggestions,
        'total_count': total_count,
        'category_stats': category_stats,
    }
    return render(request, 'suggestions/admin/dashboard.html', context)


def admin_logout(request):
    """管理员登出"""
    request.session.flush()
    return redirect('index')


def network_info(request):
    """网络信息API接口"""
    local_ip = get_local_ip()
    server_port = request.META.get('SERVER_PORT', '8000')

    return JsonResponse({
        'local_ip': local_ip,
        'server_port': server_port,
        'network_url': f"http://{local_ip}:{server_port}/submit/" if local_ip != "127.0.0.1" else None,
        'local_url': request.build_absolute_uri('/submit/'),
        'user_agent': request.META.get('HTTP_USER_AGENT', ''),
        'client_ip': request.META.get('REMOTE_ADDR', '')
    })


def qr_debug(request):
    """二维码调试页面"""
    local_ip = get_local_ip()
    server_port = request.META.get('SERVER_PORT', '8000')

    # 测试不同的URL方案
    url_variants = [
        {
            'name': '网络访问URL',
            'url': f"http://{local_ip}:{server_port}/submit/",
            'description': '手机和电脑在同一网络时可访问'
        },
        {
            'name': '本地访问URL',
            'url': request.build_absolute_uri('/submit/'),
            'description': '仅在电脑本地可访问'
        },
        {
            'name': '简化网络URL',
            'url': f"http://{local_ip}/submit/",
            'description': '省略端口号（需要服务器运行在80端口）'
        }
    ]

    context = {
        'local_ip': local_ip,
        'server_port': server_port,
        'url_variants': url_variants,
        'is_network_accessible': local_ip != "127.0.0.1"
    }

    return render(request, 'suggestions/qr_debug.html', context)
