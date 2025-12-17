import { useState, useMemo } from 'react';
import { Box, Heading, VStack, Text, Spinner, Flex, Badge, Button, Input } from '@chakra-ui/react';
import { useNavigate } from 'react-router-dom';
import { Search, X, Download, RefreshCw } from 'lucide-react';
import { useArticles } from '../hooks/useArticles';
import { useQueryClient } from '@tanstack/react-query';
import apiClient from '../api/client';
import { toaster } from '../toast';

function ArticleListPage() {
  const { data: articles, isLoading, isError } = useArticles();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  
  const [searchKeyword, setSearchKeyword] = useState('');
  const [isCollecting, setIsCollecting] = useState(false);
  const [isAnalyzingRelations, setIsAnalyzingRelations] = useState(false);

  // 개념(태그) 기반 필터링된 기사 목록
  const filteredArticles = useMemo(() => {
    if (!articles) return [];
    if (!searchKeyword.trim()) return articles;

    const keyword = searchKeyword.toLowerCase().trim();
    
    return articles.filter(article => {
      // 제목에서 검색
      const titleMatch = 
        article.title?.toLowerCase().includes(keyword) ||
        article.title_ko?.toLowerCase().includes(keyword);
      
      // 요약에서 검색
      const summaryMatch = article.summary_ko?.toLowerCase().includes(keyword);
      
      // 개념(태그)에서 검색
      const conceptMatch = article.preview_concepts?.some(
        concept => concept.name.toLowerCase().includes(keyword)
      );
      
      return titleMatch || summaryMatch || conceptMatch;
    });
  }, [articles, searchKeyword]);

  const handleClearSearch = () => {
    setSearchKeyword('');
  };

  const handleCollect = async () => {
    if (!searchKeyword.trim()) {
      toaster.create({
        title: "키워드를 입력해주세요.",
        description: "수집할 뉴스 키워드가 필요합니다.",
        type: "warning",
        duration: 3000,
      });
      return;
    }

    setIsCollecting(true);
    try {
      // 1. 백엔드에 수집 요청
      await apiClient.post('/admin/collect', { keyword: searchKeyword });
      
      toaster.create({
        title: "수집 시작",
        description: `'${searchKeyword}' 관련 최신 뉴스를 수집합니다. (약 5초 소요)`,
        type: "success",
        duration: 5000,
      });

      // 2. 수집 시간을 고려하여 4초 후 목록 갱신
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ['articles'] });
        toaster.create({
          title: "목록 갱신",
          description: "새로운 기사가 목록에 추가되었습니다.",
          type: "info",
          duration: 3000,
        });
        setIsCollecting(false);
      }, 4000);

    } catch (error) {
      console.error("Collection failed:", error);
      toaster.create({
        title: "수집 실패",
        description: "뉴스 수집 중 오류가 발생했습니다.",
        type: "error",
        duration: 4000,
      });
      setIsCollecting(false);
    }
  };

  const handleAnalyzeRelations = async () => {
    setIsAnalyzingRelations(true);
    try {
        await apiClient.post('/admin/collect/relations');
        toaster.create({
            title: "관계 분석 시작",
            description: "모든 개념들 간의 관계를 분석합니다. (시간이 소요됩니다)",
            type: "success",
            duration: 5000,
        });

        // 3초 후 완료 가정 (실제로는 오래 걸림)
        setTimeout(() => {
            setIsAnalyzingRelations(false);
        }, 3000);

    } catch (error) {
        console.error("Relation analysis failed:", error);
        toaster.create({
            title: "요청 실패",
            description: "관계 분석 요청 중 오류가 발생했습니다.",
            type: "error",
            duration: 4000,
        });
        setIsAnalyzingRelations(false);
    }
  };

  if (isLoading) {
    return (
      <Spinner 
        size="xl" 
        position="absolute" 
        top="50%" 
        left="50%" 
        transform="translate(-50%, -50%)"
      />
    );
  }

  if (isError) {
    return (
      <Box p={8} textAlign="center">
        <Text color="red.500">기사를 불러오는 데 실패했습니다.</Text>
      </Box>
    );
  }

  return (
    <Box p={8} maxW="1000px" mx="auto">
      <Flex justify="space-between" align="center" mb={6}>
        <Heading>AI가 분석한 기사 목록</Heading>
        <Button
          colorPalette="blue"
          onClick={() => navigate('/global-map')}
          size="lg"
        >
          📚 전체 지식 맵 보기
        </Button>
      </Flex>
      
      {/* 개념(태그) 검색 및 수집 바 */}
      <Box mb={6} p={4} borderWidth={1} borderRadius="md" bg="blue.50">
        <Flex gap={3} align="center">
          <Box flex={1} position="relative">
            <Input
              placeholder="관심 키워드 검색 및 수집 (예: Generative AI)"
              value={searchKeyword}
              onChange={(e) => setSearchKeyword(e.target.value)}
              size="lg"
              bg="white"
              pr="40px"
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  handleCollect();
                }
              }}
            />
            {searchKeyword && (
              <Button
                position="absolute"
                right="8px"
                top="50%"
                transform="translateY(-50%)"
                size="sm"
                variant="ghost"
                onClick={handleClearSearch}
              >
                <X size={16} />
              </Button>
            )}
          </Box>
          
          <Button 
            colorPalette="teal" 
            size="lg" 
            onClick={handleCollect}
            loading={isCollecting}
            loadingText="수집 중..."
          >
            <Download size={20} style={{ marginRight: '8px' }} />
            뉴스 수집
          </Button>
          
          <Button
            colorPalette="purple"
            size="lg"
            onClick={handleAnalyzeRelations}
            loading={isAnalyzingRelations}
            loadingText="관계 분석 중..."
          >
            <RefreshCw size={20} style={{ marginRight: '8px' }} />
            관계 분석 (P3)
          </Button>
        </Flex>
        <Flex align="center" gap={2} mt={2} justify="flex-end">
           <Search size={16} color="#718096" />
           <Text fontSize="sm" color="gray.600">
             검색 결과: {filteredArticles.length} 건
           </Text>
        </Flex>
      </Box>

      <VStack gap={4} align="stretch">
        {filteredArticles.length === 0 && searchKeyword && (
          <Box p={8} textAlign="center" bg="gray.50" borderRadius="md">
            <Text fontSize="lg" color="gray.600">
              '{searchKeyword}' 검색 결과가 없습니다.
            </Text>
            <Text fontSize="sm" color="gray.500" mt={2}>
              다른 키워드로 검색해보세요.
            </Text>
          </Box>
        )}
        {filteredArticles.map((article) => (
          <Box 
            key={article.article_id} 
            p={4} 
            borderWidth={1} 
            borderRadius="md" 
            shadow="sm"
            bg="white"
          >
            <Heading 
              size="md" 
              mb={2}
              onClick={() => navigate(`/articles/${article.article_id}`)}
              _hover={{ textDecoration: 'underline', color: 'blue.600' }}
              cursor="pointer"
            >
              {article.title_ko || article.title}
            </Heading>
            <Text fontSize="sm" color="gray.600" lineClamp={2} mb={3}>
              {article.summary_ko}
            </Text>
            <Flex wrap="wrap" gap={2}>
              {article.preview_concepts?.map((concept) => (
                <Badge 
                  key={concept.concept_id}
                  onClick={() => navigate(`/map/${encodeURIComponent(concept.name)}`)}
                  colorPalette="purple"
                  cursor="pointer"
                  _hover={{ bg: 'purple.100' }}
                >
                  {concept.name}
                </Badge>
              ))}
            </Flex>
          </Box>
        ))}
      </VStack>
    </Box>
  );
}

export default ArticleListPage;