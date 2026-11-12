import React from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, Microscope, Heart } from 'lucide-react';

const AboutPage: React.FC = () => {
  return (
    <div className="bg-white">
      {/* Hero Section */}
      <section className="relative bg-gradient-to-r from-blue-900 to-indigo-800 text-white">
        <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1532187863486-abf9dbad1b69?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80')] bg-cover bg-center opacity-20"></div>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 relative z-10">
          <div className="text-center">
            <h1 className="text-4xl md:text-5xl font-bold mb-6">About NeuroDetect</h1>
            <p className="text-xl max-w-3xl mx-auto text-blue-100">
              We're on a mission to revolutionize Huntington Disease detection through innovative AI technology.
            </p>
          </div>
        </div>
      </section>

      {/* Our Story Section */}
      <section className="py-16 md:py-24">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-3xl font-bold text-gray-900 mb-6">Our Story</h2>
              <p className="text-lg text-gray-600 mb-4">
                NeuroDetect is a portfolio project built by a computer science graduate to explore how machine learning and speech analysis could be applied to neurodegenerative disease screening.
              </p>
              <p className="text-lg text-gray-600 mb-4">
                It combines audio preprocessing (noise reduction, silence trimming, MFCC feature extraction), a small neural network classifier built with TensorFlow/Keras, a Flask API, and a React frontend.
              </p>
              <p className="text-lg text-gray-600">
                The model is trained on a very small dataset, has not been clinically validated, and should not be used for any medical decision.
              </p>
            </div>
            <div className="rounded-lg overflow-hidden shadow-xl">
              <img 
                src="https://images.unsplash.com/photo-1551190822-a9333d879b1f?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80" 
                alt="Medical researchers working together" 
                className="w-full h-auto"
              />
            </div>
          </div>
        </div>
      </section>

      {/* Our Mission Section */}
      <section className="py-16 md:py-24 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl font-bold text-gray-900 mb-6">Our Mission</h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto mb-12">
            The goals of this project are learning, experimentation, and honest engineering around a hard problem.
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white p-8 rounded-xl shadow-sm">
              <div className="bg-blue-100 p-3 rounded-full w-14 h-14 flex items-center justify-center mx-auto mb-6">
                <Microscope className="h-8 w-8 text-blue-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">Research</h3>
              <p className="text-gray-600">
                Explore audio features and simple neural networks, and report evaluation results transparently, including their limits.
              </p>
            </div>
            
            <div className="bg-white p-8 rounded-xl shadow-sm">
              <div className="bg-blue-100 p-3 rounded-full w-14 h-14 flex items-center justify-center mx-auto mb-6">
                <BookOpen className="h-8 w-8 text-blue-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">Education</h3>
              <p className="text-gray-600">
                Show an end-to-end ML workflow: data preparation, training, evaluation, an API, and a user interface.
              </p>
            </div>
            
            <div className="bg-white p-8 rounded-xl shadow-sm">
              <div className="bg-blue-100 p-3 rounded-full w-14 h-14 flex items-center justify-center mx-auto mb-6">
                <Heart className="h-8 w-8 text-blue-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">Support</h3>
              <p className="text-gray-600">
                Keep the code open so others can review it, reproduce results, and suggest improvements.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* About the Project Section */}
      <section className="py-16 md:py-24">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">Limitations</h2>
          <p className="text-lg text-gray-600 mb-4">
            This is a student research prototype. It is trained on only a handful of audio clips, it has not been
            reviewed by clinicians, and no clinical trials have been run. It must not be used to screen for,
            diagnose, or rule out any medical condition.
          </p>
          <p className="text-lg text-gray-600">
            If you are concerned about Huntington Disease, please speak with a qualified healthcare professional.
          </p>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-16 md:py-24 bg-gradient-to-r from-blue-800 to-indigo-900 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold mb-6">Explore the Code</h2>
          <p className="text-xl mb-8 max-w-3xl mx-auto">
            The project is open source. Feedback, issues, and suggestions are welcome.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <a href="https://github.com/yshak369/Huntington-Disease-Detection-AI" target="_blank" rel="noopener noreferrer" className="bg-white text-blue-800 hover:bg-blue-50 font-bold py-3 px-8 rounded-lg transition-colors inline-flex items-center justify-center">
              View on GitHub
            </a>
            <Link to="/contact" className="bg-transparent hover:bg-white/10 border-2 border-white text-white font-bold py-3 px-8 rounded-lg transition-colors inline-flex items-center justify-center">
              Contact
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

export default AboutPage;