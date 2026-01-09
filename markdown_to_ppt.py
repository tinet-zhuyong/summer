#!/usr/bin/env python3
"""
Markdown to PowerPoint 转换脚本
将Markdown格式的PPT转换为标准.pptx文件
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import re


def read_markdown(markdown_path):
    """读取Markdown文件内容"""
    with open(markdown_path, 'r', encoding='utf-8') as f:
        return f.read()


def parse_slides(markdown_content):
    """解析Markdown内容为幻灯片列表"""
    # 按 --- 分割幻灯片
    slide_sections = re.split(r'^---$', markdown_content, flags=re.MULTILINE)
    
    slides = []
    for section in slide_sections:
        section = section.strip()
        if not section:
            continue
            
        # 解析标题和内容
        lines = section.split('\n')
        title = ''
        content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            if line.startswith('# ') and not title:
                title = line[2:]
            elif line.startswith('## '):
                content.append(('subtitle', line[3:]))
            elif line.startswith('- '):
                content.append(('bullet', line[2:]))
            elif line.startswith('|') and '|' in line:
                content.append(('table', line))
            else:
                content.append(('text', line))
        
        slides.append({'title': title, 'content': content})
    
    return slides


def create_table(slide, table_lines, left, top, width, height):
    """在幻灯片中创建表格"""
    if not table_lines:
        return
        
    # 解析表格数据
    headers = []
    rows = []
    
    for line in table_lines:
        if line.startswith('|'):
            # 移除首尾的 |
            cells = [cell.strip() for cell in line[1:-1].split('|')]
            if not headers:
                headers = cells
            elif not all(cell == '-' for cell in cells):  # 跳过分隔线
                rows.append(cells)
    
    if not headers or not rows:
        return
        
    # 创建表格
    rows_count = len(rows) + 1  # +1 表示表头
    cols_count = len(headers)
    
    table = slide.shapes.add_table(rows_count, cols_count, left, top, width, height).table
    
    # 设置表头样式
    for col_idx, header in enumerate(headers):
        cell = table.cell(0, col_idx)
        cell.text = header
        # 设置表头背景色
        fill = cell.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(52, 152, 219)  # 蓝色
        # 设置表头文字样式
        for paragraph in cell.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = RGBColor(255, 255, 255)  # 白色
                run.font.bold = True
                run.font.size = Pt(14)
            paragraph.alignment = PP_ALIGN.CENTER
    
    # 设置表格内容
    for row_idx, row_data in enumerate(rows):
        for col_idx, cell_data in enumerate(row_data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.text = cell_data
            # 设置文字样式
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(12)
                paragraph.alignment = PP_ALIGN.LEFT
    
    # 调整列宽
    for col_idx in range(cols_count):
        table.columns[col_idx].width = Inches(width.inches / cols_count)


def create_ppt(slides, output_path):
    """创建PowerPoint文件"""
    # 创建演示文稿
    prs = Presentation()
    
    for idx, slide_data in enumerate(slides):
        title = slide_data['title']
        content = slide_data['content']
        
        # 选择幻灯片布局
        if idx == 0:  # 标题页
            slide_layout = prs.slide_layouts[0]  # 标题幻灯片
        else:
            slide_layout = prs.slide_layouts[1]  # 标题和内容
        
        slide = prs.slides.add_slide(slide_layout)
        
        # 设置标题
        title_shape = slide.shapes.title
        title_shape.text = title
        title_shape.text_frame.paragraphs[0].font.size = Pt(32)
        title_shape.text_frame.paragraphs[0].font.bold = True
        title_shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(44, 62, 80)  # 深灰色
        
        if idx == 0:  # 标题页
            # 添加副标题
            if content:
                subtitle_shape = slide.shapes.placeholders[1]
                subtitle_shape.text = content[0][1] if content[0][0] == 'text' else str(content[0][1])
                subtitle_shape.text_frame.paragraphs[0].font.size = Pt(20)
                subtitle_shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(52, 152, 219)  # 蓝色
        else:
            # 添加内容
            content_shape = slide.shapes.placeholders[1]
            text_frame = content_shape.text_frame
            text_frame.clear()  # 清空默认内容
            
            # 处理表格内容
            table_lines = []
            other_content = []
            
            for item_type, item_content in content:
                if item_type == 'table':
                    table_lines.append(item_content)
                else:
                    other_content.append((item_type, item_content))
            
            # 先添加非表格内容
            for item_type, item_content in other_content:
                if item_type == 'subtitle':
                    p = text_frame.add_paragraph()
                    p.text = item_content
                    p.font.size = Pt(24)
                    p.font.bold = True
                    p.font.color.rgb = RGBColor(52, 152, 219)  # 蓝色
                    p.space_after = Pt(12)
                elif item_type == 'bullet':
                    p = text_frame.add_paragraph()
                    p.text = item_content
                    p.level = 0
                    p.font.size = Pt(18)
                    p.space_after = Pt(8)
                else:
                    p = text_frame.add_paragraph()
                    p.text = item_content
                    p.font.size = Pt(18)
                    p.space_after = Pt(8)
            
            # 添加表格
            if table_lines:
                left = Inches(1)
                top = Inches(3)
                width = Inches(8)
                height = Inches(3)
                create_table(slide, table_lines, left, top, width, height)
    
    # 保存PowerPoint文件
    prs.save(output_path)
    print(f"PPT文件已生成: {output_path}")


def main():
    """主函数"""
    # 配置参数
    markdown_path = 'c:\\Users\\12642\\Desktop\\summer\\成都Java架构师薪酬调研报告_202512.pptx.md'
    output_path = 'c:\\Users\\12642\\Desktop\\summer\\成都Java架构师薪酬调研报告_202512.pptx'
    
    # 执行转换
    print("正在读取Markdown文件...")
    markdown_content = read_markdown(markdown_path)
    
    print("正在解析幻灯片内容...")
    slides = parse_slides(markdown_content)
    
    print(f"共解析到 {len(slides)} 张幻灯片")
    
    print("正在生成PPT文件...")
    create_ppt(slides, output_path)
    
    print("转换完成!")


if __name__ == "__main__":
    main()
