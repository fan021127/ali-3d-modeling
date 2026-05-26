import random
import re

class DesignAnalyzer:
    def __init__(self):
        self.object_db = {
            '花瓶': {
                'category': '容器',
                'model': 'vase',
                'shapes': ['圆形', '椭圆形', '细颈', '宽口'],
                'styles': ['古典', '现代', '极简', '波西米亚'],
                'keywords': ['花瓶', '插花', '花艺', '装饰']
            },
            '杯子': {
                'category': '容器',
                'model': 'cup',
                'shapes': ['圆柱', '锥形', '带把手'],
                'styles': ['简约', '卡通', '日式', '欧式'],
                'keywords': ['杯子', '水杯', '茶杯', '咖啡杯', '马克杯']
            },
            '碗': {
                'category': '容器',
                'model': 'bowl',
                'shapes': ['半球', '宽口', '深碗'],
                'styles': ['中式', '日式', '西式', '陶瓷'],
                'keywords': ['碗', '饭碗', '汤碗']
            },
            '桌子': {
                'category': '家具',
                'model': 'table',
                'shapes': ['长方形', '圆形', '正方形'],
                'styles': ['现代', '北欧', '工业', '中式'],
                'keywords': ['桌子', '书桌', '餐桌', '书桌', '办公桌', '茶几']
            },
            '椅子': {
                'category': '家具',
                'model': 'chair',
                'shapes': ['标准', '扶手椅', '高脚', '躺椅'],
                'styles': ['现代', '古典', '北欧', '工业'],
                'keywords': ['椅子', '凳子', '座椅', '沙发']
            },
            '房子': {
                'category': '建筑',
                'model': 'house',
                'shapes': ['平房', '两层', '别墅'],
                'styles': ['现代', '古典', '日式', '欧式'],
                'keywords': ['房子', '别墅', '房屋', '小屋', '住宅']
            },
            '塔': {
                'category': '建筑',
                'model': 'tower',
                'shapes': ['尖顶', '圆顶', '平顶'],
                'styles': ['古典', '哥特', '东方', '现代'],
                'keywords': ['塔', '钟楼', '灯塔', '城堡']
            },
            '灯': {
                'category': '装饰',
                'model': 'lamp',
                'shapes': ['球形', '圆锥', '圆柱', '蘑菇'],
                'styles': ['现代', '复古', '北欧', '工业'],
                'keywords': ['灯', '台灯', '吊灯', '落地灯']
            },
            '手机': {
                'category': '电子产品',
                'model': 'phone',
                'shapes': ['直板', '翻盖'],
                'styles': ['现代', '极简', '科技'],
                'keywords': ['手机', '电话', '智能手机']
            },
            '电脑': {
                'category': '电子产品',
                'model': 'laptop',
                'shapes': ['翻盖', '平板'],
                'styles': ['现代', '极简', '科技', '商务'],
                'keywords': ['电脑', '笔记本', '笔记本电脑', '平板']
            },
            '汽车': {
                'category': '交通工具',
                'model': 'car',
                'shapes': ['轿车', 'SUV', '跑车'],
                'styles': ['现代', '复古', '未来', '运动'],
                'keywords': ['汽车', '小车', '轿车', '跑车', '车辆']
            },
            '飞机': {
                'category': '交通工具',
                'model': 'airplane',
                'shapes': ['客机', '战斗机', '小型'],
                'styles': ['现代', '未来', '科幻'],
                'keywords': ['飞机', '客机', '战斗机', '飞碟']
            },
            '帽子': {
                'category': '服饰',
                'model': 'hat',
                'shapes': ['圆顶', '宽沿', '棒球', '礼帽'],
                'styles': ['时尚', '运动', '休闲', '正式'],
                'keywords': ['帽子', '遮阳帽', '棒球帽', '礼帽']
            },
            '球': {
                'category': '运动',
                'model': 'ball',
                'shapes': ['标准', '大号', '小号'],
                'styles': ['运动', '休闲', '卡通'],
                'keywords': ['球', '篮球', '足球', '排球', '乒乓球']
            },
            '时钟': {
                'category': '装饰',
                'model': 'clock',
                'shapes': ['圆形', '方形', '椭圆'],
                'styles': ['现代', '古典', '极简', '复古'],
                'keywords': ['时钟', '钟表', '挂钟', '闹钟']
            },
            '吉他': {
                'category': '乐器',
                'model': 'guitar',
                'shapes': ['古典', '民谣', '电吉他'],
                'styles': ['古典', '现代', '摇滚', '民谣'],
                'keywords': ['吉他', '乐器', '弦乐器']
            }
        }
        
        self.shape_map = {
            '圆': 'round', '球': 'round', '柱': 'cylinder',
            '方': 'square', '长方': 'box', '正方': 'cube',
            '三角': 'triangle', '金字塔': 'pyramid',
            '锥': 'cone', '尖': 'cone',
            '流线': 'organic', '曲面': 'organic', '不规则': 'organic'
        }
        
        self.style_map = {
            '现代': 'modern', '简约': 'modern', '极简': 'minimalist',
            '古典': 'classic', '传统': 'classic', '复古': 'vintage',
            '未来': 'futuristic', '科技': 'futuristic', '科幻': 'futuristic',
            '自然': 'natural', '有机': 'natural', '生态': 'natural',
            '艺术': 'artistic', '创意': 'artistic', '抽象': 'artistic'
        }
    
    def analyze_idea(self, user_input):
        detected_object = self._detect_object(user_input)
        shape_hint = self._detect_shape_hint(user_input)
        style_hint = self._detect_style_hint(user_input)
        
        designs = []
        
        if detected_object:
            obj_info = self.object_db[detected_object]
            base_model = obj_info['model']
            
            shapes = obj_info['shapes'][:4]
            styles = obj_info['styles'][:4]
            
            for i in range(4):
                shape = shapes[i % len(shapes)]
                style = styles[i % len(styles)]
                
                if shape_hint and i == 0:
                    shape = shape_hint
                if style_hint and i == 0:
                    style = style_hint
                
                designs.append({
                    'id': i + 1,
                    'name': f'{style}{detected_object}',
                    'description': f'{style}风格的{shape}{detected_object}，适合{obj_info["category"]}使用场景',
                    'model': base_model,
                    'shape': shape,
                    'style': style,
                    'category': obj_info['category'],
                    'variant': i
                })
        else:
            generic_models = ['vase', 'cup', 'bowl', 'table', 'chair', 'house', 'tower', 'lamp', 'phone', 'laptop', 'car', 'hat', 'ball', 'clock', 'guitar']
            styles_list = ['现代简约', '古典优雅', '未来科技', '自然有机']
            shapes_list = ['圆形', '方形', '流线型', '复合']
            
            for i in range(4):
                model = generic_models[i % len(generic_models)]
                designs.append({
                    'id': i + 1,
                    'name': f'{styles_list[i]}设计',
                    'description': f'{shapes_list[i]}的{styles_list[i]}物体，融合了{", ".join(self._extract_keywords(user_input)[:3])}元素',
                    'model': model,
                    'shape': shapes_list[i],
                    'style': styles_list[i],
                    'category': '自定义',
                    'variant': i
                })
        
        return {
            'keywords': self._extract_keywords(user_input),
            'detected_object': detected_object or '自定义物体',
            'designs': designs
        }
    
    def _detect_object(self, text):
        best_match = None
        best_score = 0
        
        for obj_name, obj_info in self.object_db.items():
            score = 0
            for keyword in obj_info['keywords']:
                if keyword in text:
                    score += len(keyword)
            
            if obj_name in text:
                score += len(obj_name) * 2
            
            if score > best_score:
                best_score = score
                best_match = obj_name
        
        return best_match if best_score > 0 else None
    
    def _detect_shape_hint(self, text):
        for pattern, shape in self.shape_map.items():
            if pattern in text:
                return shape
        return None
    
    def _detect_style_hint(self, text):
        for pattern, style in self.style_map.items():
            if pattern in text:
                return style
        return None
    
    def _extract_keywords(self, text):
        keywords = []
        
        all_keywords = set()
        for obj_info in self.object_db.values():
            all_keywords.update(obj_info['keywords'])
        
        common_words = {'的', '是', '在', '有', '和', '与', '或', '一个', '这个', '那个', '想要', '需要', '设计', '生成', '制作'}
        
        words = re.findall(r'[\u4e00-\u9fa5]{2,}', text)
        for word in words:
            if word not in common_words and len(word) >= 2:
                keywords.append(word)
        
        return list(set(keywords))[:8]