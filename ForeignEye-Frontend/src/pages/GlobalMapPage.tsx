import { useEffect, useState } from 'react';
import type { Node } from 'reactflow';
import {
  Box,
  Flex,
  Spinner,
  Heading,
  Text,
  Stack,
  Button,
  Badge,
  VStack,
  HStack,
  DialogRoot,
  DialogContent,
  DialogHeader,
  DialogBody,
  DialogCloseTrigger,
  DialogTitle,
} from '@chakra-ui/react';
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  useReactFlow,
  type NodeTypes,
} from 'reactflow';
import 'reactflow/dist/style.css';
import MyConceptNode from '../components/nodes/MyConceptNode';
import ArticleNode from '../components/nodes/ArticleNode';
import RelativeNode from '../components/nodes/RelativeNode';
import { useKnowledgeMap } from '../hooks/useKnowledgeMap';
import { getLayoutedElements } from '../utils/graphLayout';

interface InsightData {
  summary: string;
  trends: string;
  recommendations: string[];
}

const nodeTypes: NodeTypes = {
  myConceptNode: MyConceptNode,
  articleNode: ArticleNode,
  relativeNode: RelativeNode,
};

function GlobalMapPage() {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [insightData, setInsightData] = useState<InsightData | null>(null);
  const [isLoadingInsight, setIsLoadingInsight] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { fitView } = useReactFlow();

  const { data: graphData, isLoading, error } = useKnowledgeMap();

  useEffect(() => {
    if (graphData?.nodes && graphData?.edges) {
      // dagre 레이아웃 적용
      const layouted = getLayoutedElements(
        graphData.nodes,
        graphData.edges,
        'TB' // Top-to-Bottom 방향
      );
      
      setNodes(layouted.nodes);
      setEdges(layouted.edges);
      
      // 레이아웃 적용 후 화면 중앙 정렬
      setTimeout(() => {
        fitView({ padding: 0.2, duration: 300 });
      }, 50);
    }
  }, [graphData, setNodes, setEdges, fitView]);

  const handleFetchInsight = async () => {
    setIsLoadingInsight(true);
    try {
      const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || '/api/v1';
      const response = await fetch(`${apiBaseUrl}/analysis/insight`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      if (!response.ok) throw new Error('인사이트 분석에 실패했습니다.');
      const result = await response.json();
      setInsightData(result.data);
      setIsModalOpen(true);
    } catch (error) {
      console.error('AI 인사이트 분석 실패:', error);
      alert(error instanceof Error ? error.message : '알 수 없는 오류가 발생했습니다.');
    } finally {
      setIsLoadingInsight(false);
    }
  };

  if (isLoading) {
    return (
      <Flex w="100%" h="100vh" align="center" justify="center">
        <Stack gap={4} align="center">
          <Spinner size="xl" color="blue.500" />
          <Text fontSize="lg" color="gray.600">전체 지식 맵을 불러오는 중...</Text>
        </Stack>
      </Flex>
    );
  }

  if (error) {
    return (
      <Flex w="100%" h="100vh" align="center" justify="center">
        <Stack gap={4} align="center">
          <Heading size="lg" color="red.500">오류가 발생했습니다</Heading>
          <Text color="gray.600">
            {error instanceof Error ? error.message : '알 수 없는 오류'}
          </Text>
        </Stack>
      </Flex>
    );
  }

  if (!graphData || nodes.length === 0) {
    return (
      <Flex w="100%" h="100vh" align="center" justify="center">
        <Stack gap={4} align="center">
          <Heading size="lg" color="gray.500">수집한 개념이 없습니다</Heading>
          <Text color="gray.600">기사를 읽고 개념을 수집해보세요!</Text>
        </Stack>
      </Flex>
    );
  }

  return (
    <Flex w="100%" h="100vh" flexDirection="column">
      <Box bg="white" borderBottom="1px" borderColor="gray.200" px={6} py={4}>
        <Heading size="md" color="gray.700">📚 전체 지식 맵</Heading>
        <Text fontSize="sm" color="gray.500" mt={1}>
          {nodes.length}개의 개념 · {edges.length}개의 연결
        </Text>
      </Box>

      <Box flex="1" position="relative">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          nodeTypes={nodeTypes}
          defaultEdgeOptions={{
            animated: true,
            style: { stroke: '#6366f1', strokeWidth: 2 },
            labelStyle: { fill: '#4b5563', fontWeight: 600, fontSize: 12 },
            labelBgStyle: { fill: '#ffffff', fillOpacity: 0.9 },
          }}
          fitView
          fitViewOptions={{ padding: 0.2 }}
          minZoom={0.1}
          maxZoom={2}
        >
          <Background />
          <Controls />
          <MiniMap nodeColor={(node: Node) =>
            node.type === 'myConceptNode' ? '#4299E1' : '#E2E8F0'} />
        </ReactFlow>

        {/* AI 인사이트 버튼 */}
        <Button
          position="absolute"
          top={6}
          right={6}
          size="lg"
          colorScheme="purple"
          borderRadius="full"
          boxShadow="2xl"
          onClick={handleFetchInsight}
          _hover={{ transform: 'scale(1.1)', boxShadow: '2xl' }}
          transition="all 0.2s"
          zIndex={10}
          width="60px"
          height="60px"
          disabled={isLoadingInsight}
        >
          {isLoadingInsight ? <Spinner size="md" /> : <Text fontSize="2xl">🧠</Text>}
        </Button>
      </Box>

      <DialogRoot open={isModalOpen} onOpenChange={(e) => setIsModalOpen(e.open)} size="xl">
        <DialogContent>
          <DialogHeader>
            <HStack>
              <Text fontSize="2xl">🧠</Text>
              <DialogTitle>AI 인사이트 리포트</DialogTitle>
            </HStack>
            <DialogCloseTrigger />
          </DialogHeader>
          <DialogBody pb={6}>
            {insightData ? (
              <VStack align="stretch" gap={6}>
                {/* Summary Section */}
                <Box p={4} bg="purple.50" borderRadius="md" borderLeft="4px" borderColor="purple.500">
                  <Heading size="sm" mb={2} color="purple.700">📊 당신의 기술 관심사</Heading>
                  <Text color="gray.700" whiteSpace="pre-line">{insightData.summary}</Text>
                </Box>

                <Box h="1px" bg="gray.200" my={4} />

                {/* Trends Section */}   {/* ✅ 주석 수정 */}
                <Box>
                  <Heading size="sm" mb={2} color="blue.700">📈 기술 트렌드 분석</Heading>
                  <Text color="gray.700" whiteSpace="pre-line">{insightData.trends}</Text>
                </Box>

                <Box h="1px" bg="gray.200" my={4} />

                {/* Recommendations Section */}   {/* ✅ 주석 수정 */}
                <Box>
                  <Heading size="sm" mb={3} color="green.700">💡 다음에 학습할 주제</Heading>
                  <HStack flexWrap="wrap" gap={2}>
                    {insightData.recommendations.map((keyword, index) => (
                      <Badge
                        key={index}
                        colorScheme="green"
                        fontSize="sm"
                        px={3}
                        py={1}
                        borderRadius="full"
                        cursor="pointer"
                        _hover={{ bg: 'green.600', color: 'white', transform: 'scale(1.05)' }}
                        transition="all 0.2s"
                      >
                        {keyword}
                      </Badge>
                    ))}
                  </HStack>
                </Box>
              </VStack>
            ) : (
              <Text color="gray.500">데이터를 불러오는 중...</Text>
            )}
          </DialogBody>
        </DialogContent>
      </DialogRoot>
    </Flex>
  );
}

export default GlobalMapPage;
