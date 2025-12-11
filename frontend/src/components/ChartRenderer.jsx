// import React from 'react';
// import {
//   Chart as ChartJS,
//   CategoryScale,
//   LinearScale,
//   BarElement,
//   LineElement,
//   ArcElement,
//   PointElement,
//   Title,
//   Tooltip,
//   Legend
// } from 'chart.js';
// import { Bar, Line, Pie } from 'react-chartjs-2';

// // Register Chart.js components ONCE
// ChartJS.register(
//   CategoryScale,
//   LinearScale,
//   BarElement,
//   LineElement,
//   ArcElement,
//   PointElement,
//   Title,
//   Tooltip,
//   Legend
// );

// const ChartRenderer = ({ data, chartType }) => {
//   // Return null if no data
//   if (!data || !Array.isArray(data) || data.length === 0) {
//     console.log('ChartRenderer: No data to display');
//     return null;
//   }

//   // Return null if invalid chart type
//   if (!chartType || !['bar', 'line', 'pie'].includes(chartType)) {
//     console.log('ChartRenderer: Invalid chart type:', chartType);
//     return null;
//   }

//   const generateChartData = () => {
//     try {
//       const keys = Object.keys(data[0]);
      
//       if (keys.length < 2) {
//         console.error('ChartRenderer: Not enough columns for chart');
//         return null;
//       }

//       const labelKey = keys[0];
//       const valueKey = keys[1];

//       const labels = data.map(row => {
//         const label = row[labelKey];
//         if (label === null || label === undefined) return 'N/A';
//         const labelStr = String(label);
//         return labelStr.length > 30 ? labelStr.substring(0, 30) + '...' : labelStr;
//       });

//       const values = data.map(row => {
//         const value = row[valueKey];
//         const numValue = Number(value);
//         return isNaN(numValue) ? 0 : numValue;
//       });

//       // Color palette - purple/pink gradient theme
//       const colors = [
//         'rgba(102, 126, 234, 0.8)',
//         'rgba(118, 75, 162, 0.8)',
//         'rgba(237, 100, 166, 0.8)',
//         'rgba(255, 154, 158, 0.8)',
//         'rgba(255, 191, 105, 0.8)',
//         'rgba(181, 234, 215, 0.8)',
//         'rgba(199, 249, 204, 0.8)',
//         'rgba(244, 162, 97, 0.8)',
//         'rgba(233, 196, 106, 0.8)',
//         'rgba(42, 157, 143, 0.8)'
//       ];

//       const borderColors = colors.map(c => c.replace('0.8', '1'));

//       return {
//         labels,
//         datasets: [{
//           label: valueKey.replace(/_/g, ' ').toUpperCase(),
//           data: values,
//           backgroundColor: chartType === 'pie' ? colors : 'rgba(102, 126, 234, 0.8)',
//           borderColor: chartType === 'pie' ? borderColors : 'rgba(102, 126, 234, 1)',
//           borderWidth: 2,
//         }]
//       };
//     } catch (error) {
//       console.error('ChartRenderer: Error generating chart data:', error);
//       return null;
//     }
//   };

//   const chartData = generateChartData();

//   if (!chartData) {
//     return (
//       <div style={{ 
//         padding: '20px', 
//         textAlign: 'center', 
//         color: '#718096',
//         background: '#f7fafc',
//         borderRadius: '8px',
//         margin: '20px 0'
//       }}>
//         Unable to generate chart from data
//       </div>
//     );
//   }

//   const options = {
//     responsive: true,
//     maintainAspectRatio: false,
//     plugins: {
//       legend: {
//         position: chartType === 'pie' ? 'right' : 'top',
//         labels: {
//           font: {
//             size: 12
//           }
//         }
//       },
//       title: {
//         display: false,
//       },
//       tooltip: {
//         backgroundColor: 'rgba(0, 0, 0, 0.8)',
//         padding: 12,
//         titleFont: {
//           size: 14
//         },
//         bodyFont: {
//           size: 13
//         }
//       }
//     },
//     ...(chartType !== 'pie' && {
//       scales: {
//         y: {
//           beginAtZero: true,
//           grid: {
//             color: 'rgba(0, 0, 0, 0.05)'
//           }
//         },
//         x: {
//           grid: {
//             display: false
//           }
//         }
//       },
//     }),
//   };

//   return (
//     <div style={{ height: '400px', marginTop: '20px', marginBottom: '20px' }}>
//       {chartType === 'bar' && <Bar data={chartData} options={options} />}
//       {chartType === 'line' && <Line data={chartData} options={options} />}
//       {chartType === 'pie' && <Pie data={chartData} options={options} />}
//     </div>
//   );
// };

// export default ChartRenderer;


import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  ArcElement,
  PointElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { Bar, Line, Pie } from 'react-chartjs-2';

// Register Chart.js components ONCE
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  ArcElement,
  PointElement,
  Title,
  Tooltip,
  Legend
);

const ChartRenderer = ({ data, chartType }) => {
  // Return null if no data
  if (!data || !Array.isArray(data) || data.length === 0) {
    console.log('ChartRenderer: No data to display');
    return null;
  }

  // Return null if invalid chart type
  if (!chartType || !['bar', 'line', 'pie'].includes(chartType)) {
    console.log('ChartRenderer: Invalid chart type:', chartType);
    return null;
  }

  const generateChartData = () => {
    try {
      const keys = Object.keys(data[0]);
      
      if (keys.length < 2) {
        console.error('ChartRenderer: Not enough columns for chart');
        return null;
      }

      const labelKey = keys[0];
      const valueKey = keys[1];

      const labels = data.map(row => {
        const label = row[labelKey];
        if (label === null || label === undefined) return 'N/A';
        const labelStr = String(label);
        return labelStr.length > 30 ? labelStr.substring(0, 30) + '...' : labelStr;
      });

      const values = data.map(row => {
        const value = row[valueKey];
        const numValue = Number(value);
        return isNaN(numValue) ? 0 : numValue;
      });

      // Color palette - purple/pink gradient theme
      const colors = [
        'rgba(102, 126, 234, 0.8)',
        'rgba(118, 75, 162, 0.8)',
        'rgba(237, 100, 166, 0.8)',
        'rgba(255, 154, 158, 0.8)',
        'rgba(255, 191, 105, 0.8)',
        'rgba(181, 234, 215, 0.8)',
        'rgba(199, 249, 204, 0.8)',
        'rgba(244, 162, 97, 0.8)',
        'rgba(233, 196, 106, 0.8)',
        'rgba(42, 157, 143, 0.8)'
      ];

      const borderColors = colors.map(c => c.replace('0.8', '1'));

      // Different configurations for different chart types
      if (chartType === 'line') {
        return {
          labels,
          datasets: [{
            label: valueKey.replace(/_/g, ' ').toUpperCase(),
            data: values,
            backgroundColor: 'rgba(102, 126, 234, 0.1)',
            borderColor: 'rgba(102, 126, 234, 1)',
            borderWidth: 3,
            fill: true,
            tension: 0.4, // Smooth curves
            pointBackgroundColor: 'rgba(102, 126, 234, 1)',
            pointBorderColor: '#fff',
            pointBorderWidth: 2,
            pointRadius: 5,
            pointHoverRadius: 7,
            pointHoverBackgroundColor: 'rgba(118, 75, 162, 1)',
            pointHoverBorderColor: '#fff',
            pointHoverBorderWidth: 3,
          }]
        };
      } else if (chartType === 'pie') {
        return {
          labels,
          datasets: [{
            label: valueKey.replace(/_/g, ' ').toUpperCase(),
            data: values,
            backgroundColor: colors,
            borderColor: borderColors,
            borderWidth: 2,
          }]
        };
      } else {
        // Bar chart
        return {
          labels,
          datasets: [{
            label: valueKey.replace(/_/g, ' ').toUpperCase(),
            data: values,
            backgroundColor: 'rgba(102, 126, 234, 0.8)',
            borderColor: 'rgba(102, 126, 234, 1)',
            borderWidth: 2,
            borderRadius: 6,
            borderSkipped: false,
          }]
        };
      }
    } catch (error) {
      console.error('ChartRenderer: Error generating chart data:', error);
      return null;
    }
  };

  const chartData = generateChartData();

  if (!chartData) {
    return (
      <div style={{ 
        padding: '20px', 
        textAlign: 'center', 
        color: '#718096',
        background: '#f7fafc',
        borderRadius: '8px',
        margin: '20px 0'
      }}>
        Unable to generate chart from data
      </div>
    );
  }

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: chartType === 'pie' ? 'right' : 'top',
        labels: {
          font: {
            size: 12,
            family: "'Inter', 'Segoe UI', sans-serif"
          },
          padding: 15,
          usePointStyle: chartType === 'line',
        }
      },
      title: {
        display: false,
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        padding: 12,
        titleFont: {
          size: 14,
          weight: 'bold'
        },
        bodyFont: {
          size: 13
        },
        borderColor: 'rgba(102, 126, 234, 0.3)',
        borderWidth: 1,
        displayColors: true,
        callbacks: {
          label: function(context) {
            let label = context.dataset.label || '';
            if (label) {
              label += ': ';
            }
            if (context.parsed.y !== null) {
              label += context.parsed.y.toLocaleString();
            } else if (context.parsed !== null) {
              label += context.parsed.toLocaleString();
            }
            return label;
          }
        }
      }
    },
    ...(chartType !== 'pie' && {
      scales: {
        y: {
          beginAtZero: true,
          grid: {
            color: 'rgba(0, 0, 0, 0.05)',
            drawBorder: false
          },
          ticks: {
            font: {
              size: 11
            },
            padding: 8,
            callback: function(value) {
              return value.toLocaleString();
            }
          }
        },
        x: {
          grid: {
            display: chartType === 'line' ? false : false,
            drawBorder: false
          },
          ticks: {
            font: {
              size: 11
            },
            padding: 8,
            maxRotation: 45,
            minRotation: 0
          }
        }
      },
      ...(chartType === 'line' && {
        interaction: {
          mode: 'index',
          intersect: false,
        },
        elements: {
          line: {
            tension: 0.4
          }
        }
      })
    }),
  };

  return (
    <div style={{ 
      height: '400px', 
      marginTop: '20px', 
      marginBottom: '20px',
      padding: '10px',
      background: '#ffffff',
      borderRadius: '8px',
      boxShadow: '0 1px 3px rgba(0, 0, 0, 0.05)'
    }}>
      {chartType === 'bar' && <Bar data={chartData} options={options} />}
      {chartType === 'line' && <Line data={chartData} options={options} />}
      {chartType === 'pie' && <Pie data={chartData} options={options} />}
    </div>
  );
};

export default ChartRenderer;