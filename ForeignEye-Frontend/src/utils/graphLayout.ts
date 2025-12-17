// src/utils/graphLayout.ts

import dagre from 'dagre';
import type { Node, Edge } from 'reactflow';
import { Position } from 'reactflow';

// 노드의 기본 크기 (추정치)
const NODE_WIDTH = 180;
const NODE_HEIGHT = 50;

export const getLayoutedElements = (nodes: Node[], edges: Edge[], direction = 'TB') => {
  const dagreGraph = new dagre.graphlib.Graph();
  dagreGraph.setDefaultEdgeLabel(() => ({}));

  // 레이아웃 방향 설정 (TB: 위->아래, LR: 왼쪽->오른쪽)
  const isHorizontal = direction === 'LR';
  dagreGraph.setGraph({ rankdir: direction });

  // 1. 모든 노드를 dagre 그래프에 등록
  nodes.forEach((node) => {
    dagreGraph.setNode(node.id, { width: NODE_WIDTH, height: NODE_HEIGHT });
  });

  // 2. 모든 엣지를 dagre 그래프에 등록
  edges.forEach((edge) => {
    dagreGraph.setEdge(edge.source, edge.target);
  });

  // 3. 위치 계산 실행
  dagre.layout(dagreGraph);

  // 4. 계산된 위치를 React Flow 노드에 적용
  const layoutedNodes = nodes.map((node) => {
    const nodeWithPosition = dagreGraph.node(node.id);
    
    // 핸들(연결점) 위치 조정
    node.targetPosition = isHorizontal ? Position.Left : Position.Top;
    node.sourcePosition = isHorizontal ? Position.Right : Position.Bottom;

    // 중심점 기준으로 좌표 보정
    node.position = {
      x: nodeWithPosition.x - NODE_WIDTH / 2,
      y: nodeWithPosition.y - NODE_HEIGHT / 2,
    };

    return node;
  });

  return { nodes: layoutedNodes, edges };
};