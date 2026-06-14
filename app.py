from flask import Flask, render_template, request, jsonify
import boto3
import uuid

app = Flask(__name__)

# AWS Lightsail 支持区域（2026版）
REGIONS = [
    # 亚太地区
    {'name': '亚太地区 (香港)', 'id': 'ap-east-1'},
    {'name': '亚太地区 (东京)', 'id': 'ap-northeast-1'},
    {'name': '亚太地区 (首尔)', 'id': 'ap-northeast-2'},
    {'name': '亚太地区 (大阪)', 'id': 'ap-northeast-3'},
    {'name': '亚太地区 (孟买)', 'id': 'ap-south-1'},
    {'name': '亚太地区 (海得拉巴)', 'id': 'ap-south-2'},
    {'name': '亚太地区 (新加坡)', 'id': 'ap-southeast-1'},
    {'name': '亚太地区 (悉尼)', 'id': 'ap-southeast-2'},
    {'name': '亚太地区 (雅加达)', 'id': 'ap-southeast-3'},
    {'name': '亚太地区 (墨尔本)', 'id': 'ap-southeast-4'},
    {'name': '亚太地区 (马来西亚)', 'id': 'ap-southeast-5'},
    {'name': '亚太地区 (泰国)', 'id': 'ap-southeast-7'},

    # 欧洲
    {'name': '欧洲 (法兰克福)', 'id': 'eu-central-1'},
    {'name': '欧洲 (苏黎世)', 'id': 'eu-central-2'},
    {'name': '欧洲 (爱尔兰)', 'id': 'eu-west-1'},
    {'name': '欧洲 (伦敦)', 'id': 'eu-west-2'},
    {'name': '欧洲 (巴黎)', 'id': 'eu-west-3'},
    {'name': '欧洲 (米兰)', 'id': 'eu-south-1'},
    {'name': '欧洲 (西班牙)', 'id': 'eu-south-2'},
    {'name': '欧洲 (斯德哥尔摩)', 'id': 'eu-north-1'},

    # 北美
    {'name': '美国东部 (弗吉尼亚北部)', 'id': 'us-east-1'},
    {'name': '美国东部 (俄亥俄)', 'id': 'us-east-2'},
    {'name': '美国西部 (加利福尼亚北部)', 'id': 'us-west-1'},
    {'name': '美国西部 (俄勒冈)', 'id': 'us-west-2'},
    {'name': '加拿大 (中部)', 'id': 'ca-central-1'},
    {'name': '加拿大 (卡尔加里)', 'id': 'ca-west-1'},

    # 中东
    {'name': '中东 (巴林)', 'id': 'me-south-1'},
    {'name': '中东 (阿联酋)', 'id': 'me-central-1'},

    # 非洲
    {'name': '非洲 (开普敦)', 'id': 'af-south-1'},

    # 南美
    {'name': '南美洲 (圣保罗)', 'id': 'sa-east-1'},

    # 以色列
    {'name': '以色列 (特拉维夫)', 'id': 'il-central-1'},
]

def get_lightsail_client(access_key, secret_key, region):
    """
    初始化 AWS Lightsail 客户端
    """
    return boto3.client(
        'lightsail',
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region
    )

@app.route('/')
def index():
    return render_template('index.html', regions=REGIONS)

@app.route('/query', methods=['POST'])
def query_resources():
    data = request.json
    try:
        client = get_lightsail_client(data['access_key'], data['secret_key'], data['region'])
        
        # 获取所有实例
        instances_raw = client.get_instances()['instances']
        # 获取所有静态IP
        static_ips_raw = client.get_static_ips()['staticIps']
        
        instances = []
        for i in instances_raw:
            instances.append({
                'name': i['name'],
                'state': i['state']['name'],
                'ip': i.get('publicIpAddress', 'N/A'), # 关机状态下可能不存在
                'ipv6': i.get('ipv6Addresses', ['N/A'])[0] if i.get('ipv6Addresses') else 'N/A'
            })
            
        static_ips = []
        for s in static_ips_raw:
            static_ips.append({
                'name': s['name'],
                'ip': s['ipAddress'],
                'attachedTo': s.get('attachedTo', '未绑定')
            })
            
        return jsonify({
            'success': True,
            'instances': instances,
            'static_ips': static_ips
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/instance_action', methods=['POST'])
def instance_action():
    data = request.json
    action = data['action'] # 'start', 'stop', 'reboot'
    try:
        client = get_lightsail_client(data['access_key'], data['secret_key'], data['region'])
        if action == 'stop':
            client.stop_instance(instanceName=data['instance_name'])
        elif action == 'reboot':
            client.reboot_instance(instanceName=data['instance_name'])
        elif action == 'start':
            client.start_instance(instanceName=data['instance_name'])
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/create_ip', methods=['POST'])
def create_ip():
    data = request.json
    try:
        client = get_lightsail_client(data['access_key'], data['secret_key'], data['region'])
        ip_name = f"IP-{uuid.uuid4().hex[:6]}"
        client.allocate_static_ip(staticIpName=ip_name)
        return jsonify({'success': True, 'name': ip_name})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/manage_ip', methods=['POST'])
def manage_ip():
    data = request.json
    action = data['action'] # 'attach', 'release'
    try:
        client = get_lightsail_client(data['access_key'], data['secret_key'], data['region'])
        if action == 'attach':
            client.attach_static_ip(staticIpName=data['ip_name'], instanceName=data['instance_name'])
        elif action == 'release':
            client.release_static_ip(staticIpName=data['ip_name'])
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
