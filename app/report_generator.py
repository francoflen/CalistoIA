"""
Generador de Reportes PDF Profesionales - Calisto IA
Versión simplificada y optimizada para Windows
Versión: 1.1
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT, TA_JUSTIFY
from datetime import datetime
from io import BytesIO


class CalistoReportGenerator:
    """Generador de reportes PDF profesionales con branding Calisto IA"""
    
    # Colores del branding
    PRIMARY_COLOR = colors.HexColor('#6366F1')  # Indigo
    SECONDARY_COLOR = colors.HexColor('#8B5CF6')  # Purple
    ACCENT_COLOR = colors.HexColor('#06B6D4')  # Cyan
    SUCCESS_COLOR = colors.HexColor('#10B981')  # Green
    WARNING_COLOR = colors.HexColor('#F59E0B')  # Amber
    DANGER_COLOR = colors.HexColor('#EF4444')  # Red
    GRAY_DARK = colors.HexColor('#1F2937')
    GRAY_LIGHT = colors.HexColor('#F3F4F6')
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Crear estilos personalizados"""
        
        # Título principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=self.PRIMARY_COLOR,
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtítulo
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=self.GRAY_DARK,
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))
        
        # Texto normal
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=self.GRAY_DARK,
            spaceAfter=12,
            alignment=TA_JUSTIFY
        ))
        
        # Texto pequeño
        self.styles.add(ParagraphStyle(
            name='SmallText',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.gray,
            spaceAfter=6
        ))
    
    def _get_score_color(self, score):
        """Obtener color según puntuación"""
        if score >= 80:
            return self.SUCCESS_COLOR
        elif score >= 60:
            return self.WARNING_COLOR
        else:
            return self.DANGER_COLOR
    
    def _get_recommendation(self, score):
        """Obtener recomendación según score"""
        if score >= 85:
            return "ALTAMENTE RECOMENDADO"
        elif score >= 70:
            return "RECOMENDADO"
        elif score >= 60:
            return "CONSIDERAR"
        else:
            return "NO RECOMENDADO"
    
    def _create_header(self, candidate_name, interview_title):
        """Crear encabezado del reporte"""
        elements = []
        
        # Logo y título
        title = Paragraph(
            '<font size=28 color="#6366F1"><b>CALISTO IA</b></font><br/>'
            '<font size=12 color="#6B7280">Sistema de Evaluación de Entrevistas</font>',
            self.styles['CustomTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # Información del candidato
        info = Paragraph(
            f'<font size=18><b>{candidate_name}</b></font><br/>'
            f'<font size=14 color="#6B7280">{interview_title}</font>',
            self.styles['CustomTitle']
        )
        elements.append(info)
        elements.append(Spacer(1, 0.5*inch))
        
        return elements
    
    def _create_summary_section(self, evaluation_data):
        """Crear sección de resumen ejecutivo"""
        elements = []
        
        # Título de sección
        elements.append(Paragraph(
            '<font size=16 color="#6366F1"><b>📊 RESUMEN EJECUTIVO</b></font>',
            self.styles['CustomSubtitle']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Score global destacado
        score = evaluation_data.get('global_score', 0)
        score_color = self._get_score_color(score)
        recommendation = self._get_recommendation(score)
        
        score_table = Table([
            [
                Paragraph(f'<font size=48 color="{score_color.hexval()}"><b>{score}</b></font>', self.styles['CustomTitle']),
                Paragraph(
                    f'<font size=14><b>PUNTUACIÓN GLOBAL</b></font><br/>'
                    f'<font size=12 color="{score_color.hexval()}"><b>{recommendation}</b></font>',
                    self.styles['CustomBody']
                )
            ]
        ], colWidths=[2*inch, 4*inch])
        
        score_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOX', (0, 0), (-1, -1), 2, self.PRIMARY_COLOR),
            ('BACKGROUND', (0, 0), (-1, -1), self.GRAY_LIGHT),
            ('PADDING', (0, 0), (-1, -1), 15),
        ]))
        
        elements.append(score_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Datos de la entrevista
        interview_info = [
            ['Fecha:', evaluation_data.get('date', 'N/A')],
            ['Duración:', f"{evaluation_data.get('duration', 0)} minutos"],
            ['Tipo:', evaluation_data.get('interview_type', 'N/A')],
        ]
        
        info_table = Table(interview_info, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), self.GRAY_DARK),
            ('TEXTCOLOR', (1, 0), (1, -1), self.PRIMARY_COLOR),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(info_table)
        elements.append(Spacer(1, 0.4*inch))
        
        return elements
    
    def _create_competencies_table(self, competencies):
        """Crear tabla de competencias evaluadas"""
        elements = []
        
        elements.append(Paragraph(
            '<font size=16 color="#6366F1"><b>🎯 COMPETENCIAS EVALUADAS</b></font>',
            self.styles['CustomSubtitle']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Encabezados
        table_data = [[
            Paragraph('<b>Competencia</b>', self.styles['CustomBody']),
            Paragraph('<b>Score</b>', self.styles['CustomBody']),
            Paragraph('<b>Nivel</b>', self.styles['CustomBody']),
            Paragraph('<b>Evaluación</b>', self.styles['CustomBody'])
        ]]
        
        # Datos de competencias
        for comp in competencies[:10]:  # Máximo 10 competencias
            score = comp.get('score', 0)
            score_color = self._get_score_color(score)
            level_map = {
                'basic': 'Básico',
                'intermediate': 'Intermedio',
                'advanced': 'Avanzado',
                'expert': 'Experto'
            }
            level = level_map.get(comp.get('level_achieved', 'basic'), 'N/A')
            
            # Evaluación visual con emojis
            if score >= 80:
                evaluation = '✅ Excelente'
            elif score >= 60:
                evaluation = '⚠️ Bueno'
            else:
                evaluation = '❌ Mejorar'
            
            table_data.append([
                Paragraph(comp.get('name', 'N/A'), self.styles['CustomBody']),
                Paragraph(f'<font color="{score_color.hexval()}"><b>{score}</b></font>', self.styles['CustomBody']),
                Paragraph(level, self.styles['CustomBody']),
                Paragraph(evaluation, self.styles['CustomBody'])
            ])
        
        # Crear tabla
        comp_table = Table(table_data, colWidths=[2.5*inch, 0.8*inch, 1.2*inch, 1.5*inch])
        comp_table.setStyle(TableStyle([
            # Encabezados
            ('BACKGROUND', (0, 0), (-1, 0), self.PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            # Datos
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ALIGN', (1, 1), (2, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.GRAY_LIGHT]),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
        ]))
        
        elements.append(comp_table)
        elements.append(Spacer(1, 0.4*inch))
        
        return elements
    
    def _create_insights_section(self, evaluation_data):
        """Crear sección de insights y recomendaciones"""
        elements = []
        
        # Fortalezas
        elements.append(Paragraph(
            '<font size=16 color="#10B981"><b>💪 FORTALEZAS IDENTIFICADAS</b></font>',
            self.styles['CustomSubtitle']
        ))
        elements.append(Spacer(1, 0.1*inch))
        
        strengths = evaluation_data.get('strengths', [])[:5]
        for i, strength in enumerate(strengths, 1):
            elements.append(Paragraph(
                f'<font color="#10B981">•</font> {strength}',
                self.styles['CustomBody']
            ))
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Áreas de mejora
        elements.append(Paragraph(
            '<font size=16 color="#F59E0B"><b>📈 ÁREAS DE MEJORA</b></font>',
            self.styles['CustomSubtitle']
        ))
        elements.append(Spacer(1, 0.1*inch))
        
        improvements = evaluation_data.get('areas_for_improvement', [])[:3]
        for i, improvement in enumerate(improvements, 1):
            elements.append(Paragraph(
                f'<font color="#F59E0B">•</font> {improvement}',
                self.styles['CustomBody']
            ))
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Recomendaciones
        elements.append(Paragraph(
            '<font size=16 color="#6366F1"><b>💡 RECOMENDACIONES</b></font>',
            self.styles['CustomSubtitle']
        ))
        elements.append(Spacer(1, 0.1*inch))
        
        recommendations = evaluation_data.get('recommendations', [])[:3]
        for i, rec in enumerate(recommendations, 1):
            elements.append(Paragraph(
                f'<font color="#6366F1">•</font> {rec}',
                self.styles['CustomBody']
            ))
        
        elements.append(Spacer(1, 0.5*inch))
        
        return elements
    
    def _create_footer(self):
        """Crear pie de página"""
        footer_text = Paragraph(
            f'<font size=9 color="#9CA3AF">Reporte generado por Calisto IA - {datetime.now().strftime("%d/%m/%Y %H:%M")}<br/>'
            f'Sistema de Evaluación de Entrevistas con Inteligencia Artificial</font>',
            ParagraphStyle(
                'Footer',
                parent=self.styles['Normal'],
                fontSize=9,
                textColor=colors.gray,
                alignment=TA_CENTER
            )
        )
        return footer_text
    
    def generate_report(self, candidate_name, interview_title, evaluation_data):
        """
        Generar reporte PDF completo
        
        Args:
            candidate_name: Nombre del candidato
            interview_title: Título del puesto/entrevista
            evaluation_data: Dict con datos de evaluación
            
        Returns:
            BytesIO buffer con el PDF generado
        """
        buffer = BytesIO()
        
        # Crear documento
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=1*inch,
            title=f"Reporte - {candidate_name}"
        )
        
        # Contenido del reporte
        elements = []
        
        # 1. Encabezado
        elements.extend(self._create_header(candidate_name, interview_title))
        
        # 2. Resumen ejecutivo
        elements.extend(self._create_summary_section(evaluation_data))
        
        # 3. Tabla de competencias
        competencies = evaluation_data.get('competencies_scores', [])
        if competencies:
            elements.extend(self._create_competencies_table(competencies))
        
        # 4. Nueva página para insights
        elements.append(PageBreak())
        
        # 5. Insights y recomendaciones
        elements.extend(self._create_insights_section(evaluation_data))
        
        # 6. Footer
        elements.append(Spacer(1, 0.5*inch))
        elements.append(self._create_footer())
        
        # Construir PDF
        doc.build(elements)
        
        # Resetear buffer
        buffer.seek(0)
        return buffer